"""Export sims2.db as a clean XML data file with stylesheet link.

The XML is pure data. Presentation lives in sims2.xsl, which the browser
applies automatically when you open sims2.xml. Edit the XSL to change
styling, swap in Tailwind / a JS framework / search filters, etc., without
touching the data file.

Default output: sims2.xml next to this script. Pass argv[1] to override.
"""

from __future__ import annotations
import json
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

HERE = Path(__file__).resolve().parent
DB = HERE / "sims2.db"
DEFAULT_OUT = HERE / "sims2.xml"
STYLESHEET_HREF = "sims2.xsl"

CATEGORY_ORDER = [
    "Comfort", "Surfaces", "Appliances", "Electronics", "Plumbing",
    "Decorative", "Lighting", "Hobbies", "Miscellaneous",
    "Pet", "Vehicles", "Garden Center", "Children",
    "Community Lot", "Shopping", "Other",
]


def category_sort_key(cat: str) -> tuple:
    if cat in CATEGORY_ORDER:
        return (0, CATEGORY_ORDER.index(cat))
    return (1, cat.lower())


def emit_motives(motives_json: str | None) -> list[str]:
    """Two shapes exist in the DB (sub-agent inconsistency):
       dict {"Comfort": 7}  -> <motive name="Comfort" delta="+7"/>
       list ["Comfort"]     -> <motive name="Comfort"/>
    """
    if not motives_json:
        return []
    try:
        data = json.loads(motives_json)
    except Exception:
        return []
    lines = ["        <motives>"]
    if isinstance(data, dict):
        for name, val in data.items():
            lines.append(
                f'          <motive name={quoteattr(str(name))} delta="{int(val):+d}"/>'
            )
    elif isinstance(data, list):
        for name in data:
            lines.append(f'          <motive name={quoteattr(str(name))}/>')
    lines.append("        </motives>")
    return lines if len(lines) > 2 else []


def render(db_path: Path, out_path: Path) -> int:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    packs = cur.execute(
        "SELECT id, name, type, release_year, release_date FROM packs "
        "ORDER BY release_date, id"
    ).fetchall()

    items_by_pack: dict[int, list] = defaultdict(list)
    for row in cur.execute(
        "SELECT id, pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, "
        "source_url FROM items ORDER BY LOWER(name)"
    ).fetchall():
        items_by_pack[row["pack_id"]].append(row)

    total = sum(len(v) for v in items_by_pack.values())

    parts: list[str] = []
    parts.append('<?xml version="1.0" encoding="UTF-8"?>')
    parts.append(f'<?xml-stylesheet type="text/xsl" href="{STYLESHEET_HREF}"?>')
    parts.append(
        f'<sims2 generated="{datetime.now().isoformat(timespec="seconds")}" '
        f'total-items="{total}" pack-count="{len(packs)}">'
    )

    for p in packs:
        items = items_by_pack.get(p["id"], [])
        if not items:
            continue
        by_cat: dict[str, list] = defaultdict(list)
        for it in items:
            by_cat[it["category"] or "Uncategorized"].append(it)

        parts.append(
            f'  <pack id="{p["id"]}" name={quoteattr(p["name"])} '
            f'type="{p["type"]}" release-year="{p["release_year"]}" '
            f'release-date="{p["release_date"]}" item-count="{len(items)}">'
        )

        for cat in sorted(by_cat.keys(), key=category_sort_key):
            cat_items = by_cat[cat]
            parts.append(
                f'    <category name={quoteattr(cat)} item-count="{len(cat_items)}">'
            )
            for it in cat_items:
                parts.append(f'      <item id="{it["id"]}">')
                parts.append(f'        <name>{escape(it["name"])}</name>')
                if it["manufacturer"]:
                    parts.append(
                        f'        <manufacturer>{escape(it["manufacturer"])}</manufacturer>'
                    )
                if it["description"]:
                    parts.append(
                        f'        <description>{escape(it["description"])}</description>'
                    )
                if it["cost_simoleons"] is not None:
                    parts.append(f'        <cost>{it["cost_simoleons"]}</cost>')
                parts.extend(emit_motives(it["motives"]))
                if it["skills_increased"]:
                    parts.append(f'        <skills>{escape(it["skills_increased"])}</skills>')
                if it["num_colours"] is not None:
                    parts.append(f'        <colours>{it["num_colours"]}</colours>')
                if it["source_url"]:
                    parts.append(
                        f'        <source-url>{escape(it["source_url"])}</source-url>'
                    )
                parts.append("      </item>")
            parts.append("    </category>")
        parts.append("  </pack>")

    parts.append("</sims2>")
    conn.close()

    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path.stat().st_size


def main(argv: list[str]) -> int:
    out = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUT
    size = render(DB, out)
    print(f"Wrote {out} ({size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
