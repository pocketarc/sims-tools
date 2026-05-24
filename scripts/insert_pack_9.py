#!/usr/bin/env python3
"""Insert Happy Holiday Stuff (pack_id=9) buy-mode items into sims2.db."""
import sqlite3, json, re

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 9
SOURCE_URL = 'https://sims.fandom.com/wiki/List_of_buy_mode_objects_in_The_Sims_2:_Happy_Holiday_Stuff'

raw = json.load(open('/tmp/hhs_items.json'))

# Map wiki sections to existing canonical categories used elsewhere in the DB.
CATEGORY_MAP = {
    'Decorations': 'Decorative',
    'Electronics':  'Electronics',
    'Misc':         'Misc',
    'Surfaces':     'Surfaces',
}

def split_name(name: str):
    """Return (clean_name, manufacturer) splitting on ' by '. Strip trailing
    colour-variant parens off the manufacturer if present."""
    if ' by ' not in name:
        return name, None
    head, mfr = name.split(' by ', 1)
    head = head.strip()
    mfr = mfr.strip()
    # Strip trailing parens (e.g. "(red and green)") off the manufacturer
    # — that's a colour variant, not part of the company name.
    mfr_clean = re.sub(r'\s*\([^)]*\)\s*$', '', mfr).strip()
    return head, mfr_clean or None

# Description is a verbatim flavour quote/blurb from the catalog. Keep as-is.
items = []
for it in raw:
    name, mfr = split_name(it['name'])
    category = CATEGORY_MAP.get(it['section'], it['section'])
    desc = it['desc'].strip() or None
    cost = int(re.sub(r'[^\d]', '', it['price'])) if it['price'].strip() else None
    # No motives/skills info on the buy-mode list page; keep None.
    motives = None
    skills = None
    # No catalog colour counts on this page either.
    num_colours = None
    items.append((
        category, None, name, mfr, desc, cost, motives, skills, num_colours,
    ))

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()

# Safety: ensure we're not re-inserting if this script is re-run.
existing = cur.execute(
    "SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)
).fetchone()[0]
if existing:
    print(f"ABORT: pack {PACK_ID} already has {existing} items. Refusing to duplicate.")
    raise SystemExit(1)

for cat, subcat, name, mfr, desc, cost, motives, skills, colours in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (PACK_ID, cat, subcat, name, mfr, desc, cost,
         json.dumps(motives) if motives else None,
         skills, colours, SOURCE_URL),
    )
conn.commit()
n = cur.execute(
    "SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)
).fetchone()[0]
# Category breakdown for sanity.
breakdown = cur.execute(
    "SELECT category, count(*) FROM items WHERE pack_id = ? GROUP BY category ORDER BY 2 DESC",
    (PACK_ID,),
).fetchall()
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
print("Categories:")
for c, k in breakdown:
    print(f"  {c}: {k}")
