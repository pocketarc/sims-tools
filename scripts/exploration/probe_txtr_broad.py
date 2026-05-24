"""Broader TXTR search — look for any TXTR with 'slicksuit' in its body."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package, TYPE_TXTR, extract_scenegraph_name  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"

# Look for any TXTR containing 'slicksuit' in the body
seen_names = set()
hit_count = 0
for pkg_path in sorted(GAME.rglob("*.package")):
    try:
        pkg = read_package(pkg_path)
    except Exception:
        continue
    txtrs = pkg.by_type(TYPE_TXTR)
    if not txtrs:
        continue
    for r in txtrs:
        try:
            data = r.data()
        except Exception:
            continue
        # Try to extract the name
        name = extract_scenegraph_name(data)
        if name is None:
            continue
        if "slicksuit" in name.lower() and name not in seen_names:
            seen_names.add(name)
            hit_count += 1
            print(f"TXTR {name!r}")
            print(f"  in: {pkg_path.relative_to(GAME)}")
            print(f"  group=0x{r.group_id:08X} instance=0x{r.instance_id:08X} ihi=0x{r.instance_hi:08X}")
            print(f"  size: {len(data)} bytes")
            if hit_count >= 20:
                break
    if hit_count >= 20:
        break

print(f"\nTotal unique TXTR names containing 'slicksuit': {hit_count}")
