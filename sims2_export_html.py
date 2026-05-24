"""Export sims2.db as a single browsable HTML file.

Layout:
  - Top: title, total counts, table of contents (pack jump links)
  - One section per pack (in release order)
  - Within each pack: items grouped by category (in Sims 2 buy-mode order)
  - Within each category: a table of items with name+description, cost,
    manufacturer, motives, skills, num_colours

Output defaults to sims2.html next to this script. Pass argv[1] to override.
"""

from __future__ import annotations
import html
import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "sims2.db"
DEFAULT_OUT = HERE / "sims2.html"

# Roughly matches in-game buy-mode catalog ordering. Unknown categories sort
# alphabetically at the end.
CATEGORY_ORDER = [
    "Comfort", "Surfaces", "Appliances", "Electronics", "Plumbing",
    "Decorative", "Lighting", "Hobbies", "Miscellaneous",
    "Pet", "Vehicles", "Garden Center", "Children",
    "Community Lot", "Shopping", "Other",
]

CSS = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
  line-height: 1.45;
  max-width: 1320px;
  margin: 0 auto;
  padding: 2rem 1.5rem 4rem;
  color: #1a1a1a;
  background: #fbfbf7;
}
h1 {
  font-size: 2.25rem;
  margin: 0 0 0.25rem;
  letter-spacing: -0.02em;
}
h2 {
  font-size: 1.6rem;
  margin: 3.5rem 0 0.5rem;
  padding-bottom: 0.4rem;
  border-bottom: 2px solid #2a2a2a;
  letter-spacing: -0.01em;
}
h2 small { color: #999; font-weight: 400; font-size: 0.95rem; letter-spacing: 0; }
h3 {
  font-size: 1.1rem;
  margin: 2rem 0 0.4rem;
  color: #555;
}
h3 small { color: #aaa; font-weight: 400; }
.summary { color: #666; font-size: 0.95rem; margin: 0.25rem 0 1rem; }
nav.toc {
  background: #fff;
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: 1rem 1.25rem;
  margin: 1.5rem 0 2rem;
  columns: 3;
  column-gap: 1.5rem;
}
nav.toc a {
  display: block;
  text-decoration: none;
  color: #333;
  padding: 0.2rem 0;
  font-size: 0.9rem;
  break-inside: avoid;
}
nav.toc a:hover { color: #c47a00; text-decoration: underline; }
nav.toc a .count { color: #aaa; }
table.items {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 0.5rem;
  font-size: 0.92rem;
}
table.items thead th {
  background: #f0ede4;
  padding: 0.45rem 0.6rem;
  text-align: left;
  border-bottom: 2px solid #d0c8b0;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #66614c;
  font-weight: 600;
}
table.items td {
  padding: 0.55rem 0.6rem;
  border-bottom: 1px solid #ebe6d8;
  vertical-align: top;
}
table.items tbody tr:hover { background: #fff8e7; }
.item-name { font-weight: 600; color: #1a1a1a; }
.item-desc { font-size: 0.85rem; color: #666; margin-top: 0.2rem; line-height: 1.4; }
.cost { text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; color: #c47a00; font-weight: 600; }
.mfr { color: #555; font-size: 0.85rem; }
.motives, .skills { font-size: 0.83rem; color: #555; }
.colours { text-align: center; color: #888; font-variant-numeric: tabular-nums; }
.none { color: #ccc; }
.motive-pos { color: #2e7d32; }
.motive-neg { color: #c62828; }
"""

NONE_HTML = '<span class="none">—</span>'


def fmt_cost(c: int | None) -> str:
    return f"§{c:,}" if c is not None else NONE_HTML


def fmt_manufacturer(m: str | None) -> str:
    return html.escape(m) if m else NONE_HTML


def fmt_motives(j: str | None) -> str:
    # Two shapes exist in the DB due to inconsistent original ingestion:
    #   - dict: {"Comfort": 7, "Environment": 2}  (most common; has values)
    #   - list: ["Comfort", "Energy"]             (Pets pack; just names)
    if not j:
        return NONE_HTML
    try:
        data = json.loads(j)
    except Exception:
        return html.escape(j)
    parts: list[str] = []
    if isinstance(data, dict):
        for name, val in data.items():
            cls = "motive-pos" if val > 0 else "motive-neg"
            parts.append(f'<span class="{cls}">{html.escape(str(name))} {val:+d}</span>')
    elif isinstance(data, list):
        for name in data:
            parts.append(f'<span class="motive-pos">{html.escape(str(name))}</span>')
    else:
        return html.escape(str(data))
    return " · ".join(parts) if parts else NONE_HTML


def fmt_skills(s: str | None) -> str:
    return html.escape(s) if s else NONE_HTML


def fmt_colours(c: int | None) -> str:
    return str(c) if c is not None else NONE_HTML


def category_sort_key(cat: str) -> tuple:
    if cat in CATEGORY_ORDER:
        return (0, CATEGORY_ORDER.index(cat))
    return (1, cat.lower())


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
        "SELECT id, pack_id, category, name, manufacturer, description, "
        "cost_simoleons, motives, skills_increased, num_colours FROM items "
        "ORDER BY LOWER(name)"
    ).fetchall():
        items_by_pack[row["pack_id"]].append(row)

    total_items = sum(len(v) for v in items_by_pack.values())
    parts: list[str] = []
    parts.append("<!DOCTYPE html>")
    parts.append('<html lang="en"><head>')
    parts.append('<meta charset="utf-8">')
    parts.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    parts.append("<title>The Sims 2 Items Database</title>")
    parts.append(f"<style>{CSS}</style>")
    parts.append("</head><body>")

    parts.append("<h1>The Sims 2 Items Database</h1>")
    parts.append(
        f'<p class="summary">{total_items:,} buy-mode items across '
        f'{len(packs)} packs, extracted from in-game catalog data.</p>'
    )

    parts.append('<nav class="toc">')
    for p in packs:
        count = len(items_by_pack.get(p["id"], []))
        if count == 0:
            continue
        parts.append(
            f'<a href="#pack-{p["id"]}">{html.escape(p["name"])} '
            f'<span class="count">({count})</span></a>'
        )
    parts.append("</nav>")

    pack_type_label = {"base": "base game", "expansion": "expansion", "stuff": "stuff pack"}

    for p in packs:
        items = items_by_pack.get(p["id"], [])
        if not items:
            continue
        parts.append(f'<section id="pack-{p["id"]}">')
        type_lbl = pack_type_label.get(p["type"], p["type"])
        parts.append(
            f'<h2>{html.escape(p["name"])} '
            f'<small>— {type_lbl}, {p["release_year"]}</small></h2>'
        )
        parts.append(f'<p class="summary">{len(items)} items.</p>')

        by_cat: dict[str, list] = defaultdict(list)
        for it in items:
            by_cat[it["category"] or "Uncategorized"].append(it)

        for cat in sorted(by_cat.keys(), key=category_sort_key):
            cat_items = by_cat[cat]
            parts.append(
                f'<h3>{html.escape(cat)} <small>({len(cat_items)})</small></h3>'
            )
            parts.append('<table class="items">')
            parts.append(
                "<thead><tr>"
                "<th>Item</th>"
                "<th>Cost</th>"
                "<th>Manufacturer</th>"
                "<th>Motives</th>"
                "<th>Skills</th>"
                "<th>♦</th>"
                "</tr></thead>"
            )
            parts.append("<tbody>")
            for it in cat_items:
                name_html = html.escape(it["name"])
                desc_html = (
                    f'<div class="item-desc">{html.escape(it["description"])}</div>'
                    if it["description"] else ""
                )
                parts.append("<tr>")
                parts.append(
                    f'<td><div class="item-name">{name_html}</div>{desc_html}</td>'
                )
                parts.append(f'<td class="cost">{fmt_cost(it["cost_simoleons"])}</td>')
                parts.append(f'<td class="mfr">{fmt_manufacturer(it["manufacturer"])}</td>')
                parts.append(f'<td class="motives">{fmt_motives(it["motives"])}</td>')
                parts.append(f'<td class="skills">{fmt_skills(it["skills_increased"])}</td>')
                parts.append(f'<td class="colours">{fmt_colours(it["num_colours"])}</td>')
                parts.append("</tr>")
            parts.append("</tbody></table>")

        parts.append("</section>")

    parts.append("</body></html>")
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
