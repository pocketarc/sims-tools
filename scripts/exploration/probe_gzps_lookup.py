"""Find GZPS in group 0x2C17B74A (clothing catalog) — start with Skins.package."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
TARGETS = {
    (0xEBCF3E27, 0x2C17B74A, 0x6D8DB2A3),  # GZPS — most-used variant
    (0xE519C933, 0x1C0532FA, 0xFF6B8A91),  # CRES — shared skeleton
}

# Likely candidate packages where clothing/CAS data lives
CANDIDATES = [
    "Base/TSData/Res/Catalog/Skins/Skins.package",
    "Base/TSData/Res/Catalog/Bins/globalcatbin.bundle.package",
    "Base/TSData/Res/Objects/objects.package",
]

found: dict[tuple, list[Path]] = {t: [] for t in TARGETS}

# First pass: check candidates
for cand in CANDIDATES:
    pkg_path = GAME / cand
    if not pkg_path.exists():
        continue
    try:
        pkg = read_package(pkg_path)
    except Exception as e:
        print(f"  ! {cand}: {e}", file=sys.stderr)
        continue
    for r in pkg.resources:
        key = (r.type_id, r.group_id, r.instance_id)
        if key in found:
            found[key].append(pkg_path.relative_to(GAME))

for key, paths in found.items():
    type_id, group, instance = key
    type_name = "GZPS" if type_id == 0xEBCF3E27 else "CRES"
    print(f"{type_name} group=0x{group:08X} instance=0x{instance:08X}: found in {len(paths)} packages")
    for p in paths:
        print(f"  - {p}")

# Second pass — broader sweep if not found
missing = [k for k, v in found.items() if not v]
if missing:
    print(f"\n{len(missing)} targets not in candidates. Broader sweep:")
    for pkg_path in sorted(GAME.rglob("*.package")):
        rel = pkg_path.relative_to(GAME)
        if str(rel) in CANDIDATES:
            continue
        try:
            pkg = read_package(pkg_path)
        except Exception:
            continue
        for r in pkg.resources:
            key = (r.type_id, r.group_id, r.instance_id)
            if key in missing:
                print(f"  HIT: {key} in {rel}")
                found[key].append(rel)
