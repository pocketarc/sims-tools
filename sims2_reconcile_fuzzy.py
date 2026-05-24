"""Phase 2 reconciler: auto-match DB items to catalog entries by fuzzy name + price.

For each NULL-description DB item with no exact catalog match:
- Find catalog entries within fuzzy-similarity threshold
- If exactly one candidate has matching price (and similar enough name): auto-apply
- Otherwise dump for manual review

Auto-apply updates:
- description (from catalog)
- num_colours (if catalog has it and DB is NULL)
- name (replaced with canonical catalog name — fixes DB typos)

Pass --apply to commit. Default is dry-run.
"""

from __future__ import annotations
import json
import re
import sqlite3
import sys
import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_PATH = str(HERE / "sims2.db")
CATALOG = str(HERE / "data" / "sims2_catalog.json")
REVIEW_OUT = str(HERE / "data" / "sims2_review_after_fuzzy.json")
SOURCE_TAG = "package:legacy_collection (fuzzy)"

SIMILARITY_THRESHOLD = 0.75   # difflib ratio
MAX_FUZZY_DISTANCE = 0.30     # within 30% character difference


def normalize(s: str) -> str:
    if not s: return ""
    s = s.lower()
    s = s.replace("‘","'").replace("’","'").replace("“",'"').replace("”",'"')
    s = s.replace("—","-").replace("–","-")
    s = re.sub(r"[™®©]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def reconcile_fuzzy(apply: bool = False) -> None:
    catalog = json.load(open(CATALOG))
    catalog_with_desc = [e for e in catalog if e.get("description")]
    # Index by normalized name and by price
    cat_norm = [(normalize(e["name"]), e) for e in catalog_with_desc]
    by_price: dict[int, list] = {}
    for e in catalog_with_desc:
        if e.get("price"):
            by_price.setdefault(e["price"], []).append(e)

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA busy_timeout = 30000")
    cur = conn.cursor()
    nulls = cur.execute(
        "SELECT id, pack_id, name, cost_simoleons, num_colours FROM items "
        "WHERE description IS NULL"
    ).fetchall()

    n_applied = 0
    needs_review = []
    cat_names_normalized = [n for n, _ in cat_norm]

    for item_id, pack_id, name, cost, colours in nulls:
        nname = normalize(name)
        # Get fuzzy candidates from full catalog
        close = difflib.get_close_matches(nname, cat_names_normalized, n=5, cutoff=SIMILARITY_THRESHOLD)
        candidates = []
        for c in close:
            for ce_name, ce in cat_norm:
                if ce_name == c:
                    candidates.append(ce)

        # Also pull catalog entries with matching price (different angle on the match)
        if cost is not None and cost > 0:
            for e in by_price.get(cost, []):
                if e not in candidates:
                    # Check name similarity for price-matched candidates
                    ratio = difflib.SequenceMatcher(None, nname, normalize(e["name"])).ratio()
                    if ratio >= SIMILARITY_THRESHOLD - 0.10:  # slightly looser for price-matched
                        candidates.append(e)

        # Dedupe by GUID
        seen = set()
        unique_candidates = []
        for c in candidates:
            if c.get("guid") not in seen:
                seen.add(c.get("guid"))
                unique_candidates.append(c)

        # Score: high-similarity + price-match wins
        scored = []
        for c in unique_candidates:
            ratio = difflib.SequenceMatcher(None, nname, normalize(c["name"])).ratio()
            price_match = (cost is not None and cost > 0 and c.get("price") == cost)
            score = ratio + (0.5 if price_match else 0)
            scored.append((score, ratio, price_match, c))
        scored.sort(reverse=True, key=lambda x: x[0])

        if not scored:
            needs_review.append({"db_id": item_id, "db_pack": pack_id, "db_name": name,
                                 "db_cost": cost, "candidates": []})
            continue

        top_score, top_ratio, top_price_match, top_cand = scored[0]

        # Auto-apply criteria:
        # - top candidate has matching price OR ratio >= 0.90
        # - top score > runner-up by a clear margin (avoid ambiguous picks)
        runner_up_score = scored[1][0] if len(scored) > 1 else 0
        is_clearly_best = top_score - runner_up_score >= 0.10
        can_apply = (top_price_match or top_ratio >= 0.90) and is_clearly_best

        if can_apply:
            if apply:
                cur.execute(
                    "UPDATE items SET name = ?, description = ?, "
                    "num_colours = COALESCE(num_colours, ?), "
                    "source_url = COALESCE(source_url, ?) "
                    "WHERE id = ?",
                    (top_cand["name"], top_cand["description"],
                     top_cand.get("num_colours"), SOURCE_TAG, item_id),
                )
            n_applied += 1
        else:
            needs_review.append({
                "db_id": item_id, "db_pack": pack_id, "db_name": name, "db_cost": cost,
                "candidates": [
                    {"name": c["name"], "price": c.get("price"),
                     "ratio": round(r, 3), "price_match": pm,
                     "desc_preview": (c.get("description") or "")[:80]}
                    for sc, r, pm, c in scored[:3]
                ],
            })

    if apply:
        conn.commit()
    conn.close()

    print(f"Auto-applied: {n_applied}")
    print(f"Needs manual review: {len(needs_review)}")
    print(f"Mode: {'APPLIED' if apply else 'DRY RUN'}")

    review_path = REVIEW_OUT
    open(review_path, "w").write(json.dumps(needs_review, indent=2, ensure_ascii=False))
    print(f"\nReview list written to {review_path}")


if __name__ == "__main__":
    reconcile_fuzzy(apply="--apply" in sys.argv[1:])
