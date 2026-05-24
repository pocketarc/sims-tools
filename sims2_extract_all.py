"""Extract catalog data from all Sims 2 Legacy Collection package files.

Walks the Base + EP1-EP9 + SP1-SP7 directories, parses each objects.package,
deduplicates by GUID, writes JSON to data/sims2_catalog.json (or argv[1]).

Each output entry has:
  guid:        canonical object identifier (uint32)
  name:        in-game English (US) catalog name
  description: in-game English (US) catalog description
  price:       Simoleons (uint32)
  num_colours: MMAT count for that object's group (heuristic, may be None)
  group_ids:   list of every group_id that contained this object's CTSS
  packages:    list of package file paths the object appeared in
"""

from __future__ import annotations
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sims2_dbpf import (
    read_package, parse_ctss, parse_objd, english_strings,
    TYPE_CTSS, TYPE_OBJD, TYPE_MMAT, TYPE_GZPS,
)


HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE / "data" / "sims2_catalog.json"

# The Legacy Collection install location. Pass as argv[2] to override.
ROOT = Path("/Users/bruno/Downloads/The Sims 2 Legacy Collection")
PACK_DIRS = ["Base"] + [f"EP{i}" for i in range(1, 10)] + ["SP1", "SP2", "SP4", "SP5", "SP6", "SP7"]


def extract_from_package(pkg_path: Path) -> list[dict]:
    pkg = read_package(pkg_path)

    objds_by_group: dict[int, list] = {}
    mmat_count_by_group: dict[int, int] = {}
    for r in pkg.resources:
        if r.type_id == TYPE_OBJD:
            objds_by_group.setdefault(r.group_id, []).append(r)
        elif r.type_id in (TYPE_MMAT, TYPE_GZPS):
            mmat_count_by_group[r.group_id] = mmat_count_by_group.get(r.group_id, 0) + 1

    entries: list[dict] = []
    for ctss in pkg.by_type(TYPE_CTSS):
        try:
            parsed = parse_ctss(ctss.data())
            name, desc = english_strings(parsed)
        except Exception:
            continue
        if not name:
            continue

        guid = None
        price = None
        objds = objds_by_group.get(ctss.group_id, [])
        if objds:
            try:
                info = parse_objd(objds[0].data())
                guid = info.get("guid")
                price = info.get("price")
            except Exception:
                pass

        entries.append({
            "guid": guid,
            "name": name.strip(),
            "description": (desc or "").strip() or None,
            "price": price,
            "num_colours": mmat_count_by_group.get(ctss.group_id),
            "group_id": ctss.group_id,
        })

    return entries


def merge(existing: dict, new: dict) -> dict:
    """Merge two records for the same GUID, preferring non-null/non-placeholder fields."""
    out = dict(existing)
    # Prefer the longer description (in case one source has it truncated)
    new_desc = new.get("description") or ""
    old_desc = out.get("description") or ""
    if len(new_desc) > len(old_desc):
        out["description"] = new["description"]
    # Price: take the first non-null (should be identical across packs)
    if out.get("price") in (None, 0) and new.get("price"):
        out["price"] = new["price"]
    # Name: keep the existing (first-seen)
    # num_colours: take the maximum (more packs = more recolors)
    if (new.get("num_colours") or 0) > (out.get("num_colours") or 0):
        out["num_colours"] = new["num_colours"]
    return out


def main() -> int:
    by_guid: dict[int, dict] = {}
    nameless_count = 0
    for d in PACK_DIRS:
        pkg_path = ROOT / d / "TSData" / "Res" / "Objects" / "objects.package"
        if not pkg_path.exists():
            print(f"[skip] {d}: no objects.package", file=sys.stderr)
            continue
        entries = extract_from_package(pkg_path)
        new_in_pack = 0
        for e in entries:
            if e["guid"] is None:
                nameless_count += 1
                continue
            if e["guid"] in by_guid:
                by_guid[e["guid"]] = merge(by_guid[e["guid"]], e)
            else:
                by_guid[e["guid"]] = e
                new_in_pack += 1
        print(f"  {d}: {len(entries)} catalog entries, {new_in_pack} new (unique GUIDs)", file=sys.stderr)

    print(f"\nTotal unique GUIDs: {len(by_guid)}", file=sys.stderr)
    print(f"Entries without GUID: {nameless_count}", file=sys.stderr)

    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    out_path.parent.mkdir(parents=True, exist_ok=True)
    output = sorted(by_guid.values(), key=lambda e: e["name"].lower())
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False))
    print(f"Written {out_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
