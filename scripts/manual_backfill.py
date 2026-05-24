"""Manual backfill for the 19 items the fuzzy reconciler couldn't auto-match.

For each, we identified the canonical catalog name via inspection. Apply
description + name update (canonical) + num_colours.
"""
import json, sqlite3

DB = "/Users/bruno/Life/sims2.db"
SOURCE = "package:legacy_collection (manual)"

# Map: DB id -> canonical catalog name (the actual game name)
# If the canonical name is None, the item simply doesn't exist in Legacy Collection
# (probably from a pack not in the bundle: K&B etc.) — leave NULL description.
MAPPING: dict[int, str | None] = {
    247: "Modart Noudeco Mirror",              # DB had "(3-panel)" variant suffix
    362: None,                                  # Toaster to Toaster Oven — not in catalog (K&B)
    386: None,                                  # Tree Rugs — not in catalog (K&B)
    388: None,                                  # Pots Descending from Ceiling — not in catalog (K&B)
    389: None,                                  # Flavorful Neccessities — not in catalog (K&B)
    709: "Simokyo by Mountopolis",
    719: None,                                  # "End Table" — too generic, no good match
    732: '"Lost" by Sims of the Sea',
    733: '"At Rest" by Sims of the Sea',
    753: "Almost There by Artis Cool",
    756: "This Olde Cabin by Hanz Gunterschmidt",
    760: '"Lie Like a Bear" Rug from Grim\'s Mountain Outfitters',
    761: "Throwdown by Around the World Rugs",
    772: "Aspiring Spire by Architectural Elements",
    785: "Lodging Lamp by Economical Effects",
    925: "Way Coolinary Kitchen Island",        # DB had "Way Coolinary Island"
    1350: "Basic Barre by Deuxjoint Ltd.",
    1409: "The Stodgy Badger Family Portrait",  # DB had "(Male)" variant — share desc
    1410: "The Stodgy Badger Family Portrait",  # DB had "(Female)" variant — share desc
}

catalog = json.load(open("/tmp/sims2_catalog.json"))
# Index by exact name (first occurrence wins; merge took longest desc already)
by_name = {}
for e in catalog:
    if e.get("description") and e["name"] not in by_name:
        by_name[e["name"]] = e

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()
n_applied = n_skipped = 0
for item_id, canonical in MAPPING.items():
    if canonical is None:
        n_skipped += 1
        continue
    e = by_name.get(canonical)
    if not e:
        print(f"  WARN: catalog has no entry named {canonical!r}")
        continue
    # Keep DB's variant suffix on name (don't overwrite "(Male)" etc.) — only fill description
    cur.execute(
        "UPDATE items SET description = ?, "
        "num_colours = COALESCE(num_colours, ?), "
        "source_url = COALESCE(source_url, ?) "
        "WHERE id = ?",
        (e["description"], e.get("num_colours"), SOURCE, item_id),
    )
    n_applied += 1

conn.commit()

remaining = cur.execute("SELECT COUNT(*) FROM items WHERE description IS NULL").fetchone()[0]
conn.close()

print(f"Applied: {n_applied}")
print(f"Skipped (genuinely not in catalog): {n_skipped}")
print(f"DB NULL descriptions remaining: {remaining}")
