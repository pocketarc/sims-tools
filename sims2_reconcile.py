"""Reconcile extracted Sims 2 package catalog with sims2.db.

Phase 1: For every DB item with a NULL description that matches a catalog entry
         by normalized name, fill in description and num_colours. Also record
         price mismatches for review.

Phase 2: Dump unmatched NULL-description items + a fuzzy-match suggestion list
         for manual review.

Dry-run by default. Pass --apply to actually write to the DB.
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
UNMATCHED_OUT = str(HERE / "data" / "sims2_unmatched.json")
SOURCE_TAG = "package:legacy_collection"


def normalize(s: str) -> str:
    if not s:
        return ""
    s = s.lower()
    s = s.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    s = s.replace("—", "-").replace("–", "-")
    s = re.sub(r"[™®©]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def aggressive_normalize(s: str) -> str:
    """Stricter normalizer for fuzzy matching: alphanumeric + spaces only."""
    s = normalize(s)
    s = re.sub(r"[^\w\s]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def build_catalog_index(catalog: list[dict]) -> tuple[dict, dict]:
    """Returns (name → list[entries], aggressive_name → list[entries])."""
    by_name: dict[str, list[dict]] = {}
    by_agg:  dict[str, list[dict]] = {}
    for e in catalog:
        # Only useful if it has a description (we're backfilling description)
        if not e.get("description"):
            continue
        by_name.setdefault(normalize(e["name"]), []).append(e)
        by_agg.setdefault(aggressive_normalize(e["name"]), []).append(e)
    return by_name, by_agg


def pick_best(candidates: list[dict], db_cost: int | None) -> dict | None:
    """When multiple catalog entries share a normalized name, pick the one
    whose price matches the DB. Otherwise return the one with the longest
    description."""
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]
    if db_cost is not None:
        price_match = [c for c in candidates if c.get("price") == db_cost]
        if len(price_match) == 1:
            return price_match[0]
        elif len(price_match) > 1:
            candidates = price_match
    # Pick longest description as tiebreaker
    return max(candidates, key=lambda c: len(c.get("description") or ""))


def reconcile(apply: bool = False) -> None:
    catalog = json.load(open(CATALOG))
    by_name, by_agg = build_catalog_index(catalog)

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA busy_timeout = 30000")
    cur = conn.cursor()
    items = cur.execute(
        "SELECT id, pack_id, name, cost_simoleons, description, num_colours FROM items"
    ).fetchall()

    n_desc_filled = 0
    n_clr_filled = 0
    n_already_filled = 0
    n_no_match = 0
    price_mismatches = []
    unmatched_null_desc = []

    for item_id, pack_id, name, cost, desc, colours in items:
        cand = by_name.get(normalize(name))
        if not cand:
            # Try aggressive normalization
            cand = by_agg.get(aggressive_normalize(name))
        if not cand:
            if not desc:
                unmatched_null_desc.append((item_id, pack_id, name, cost))
            n_no_match += 1
            continue

        match = pick_best(cand, cost)
        if not match:
            continue

        # Price sanity check (only flag, don't change — DB price is authoritative for now)
        if cost is not None and match.get("price") and cost != match["price"]:
            price_mismatches.append({
                "id": item_id, "name": name,
                "db_price": cost, "catalog_price": match["price"],
            })

        updates: list[tuple[str, object]] = []
        if not desc and match.get("description"):
            updates.append(("description = ?", match["description"]))
            n_desc_filled += 1
        if colours is None and match.get("num_colours"):
            updates.append(("num_colours = ?", match["num_colours"]))
            n_clr_filled += 1
        if not updates:
            n_already_filled += 1
            continue

        if apply:
            set_clauses = ", ".join(s for s, _ in updates) + ", source_url = COALESCE(source_url, ?)"
            params = [v for _, v in updates] + [SOURCE_TAG, item_id]
            cur.execute(f"UPDATE items SET {set_clauses} WHERE id = ?", params)

    if apply:
        conn.commit()
    conn.close()

    print(f"Descriptions filled:  {n_desc_filled}")
    print(f"num_colours filled:   {n_clr_filled}")
    print(f"Already had data:     {n_already_filled}")
    print(f"No catalog match:     {n_no_match}")
    print(f"  of which NULL desc: {len(unmatched_null_desc)}")
    print(f"Price mismatches:     {len(price_mismatches)} (not changed)")
    print()
    print(f"Mode: {'APPLIED' if apply else 'DRY RUN (pass --apply to commit)'}")

    if price_mismatches[:10]:
        print("\nFirst 10 price mismatches:")
        for m in price_mismatches[:10]:
            print(f"  id={m['id']:>5}  DB §{m['db_price']:<6}  Catalog §{m['catalog_price']:<6}  {m['name'][:60]}")

    # Write unmatched + fuzzy suggestions for manual review
    if unmatched_null_desc:
        review_path = UNMATCHED_OUT
        cat_names_all = list({normalize(e["name"]) for e in catalog if e.get("description")})
        out = []
        for item_id, pack_id, name, cost in unmatched_null_desc:
            close = difflib.get_close_matches(normalize(name), cat_names_all, n=3, cutoff=0.6)
            suggestions = []
            for c in close:
                # Look up candidate catalog entries for that normalized name
                for ce in by_name.get(c, []):
                    suggestions.append({
                        "name": ce["name"], "price": ce.get("price"),
                        "description_preview": (ce.get("description") or "")[:80],
                    })
            out.append({
                "db_id": item_id, "db_pack": pack_id, "db_name": name, "db_cost": cost,
                "suggestions": suggestions,
            })
        Path(review_path).write_text(json.dumps(out, indent=2, ensure_ascii=False))
        print(f"\nUnmatched + fuzzy-match suggestions written to {review_path}")


if __name__ == "__main__":
    apply_flag = "--apply" in sys.argv[1:]
    reconcile(apply=apply_flag)
