"""Probe: list every resource in group 0x7FB21ACD (the SlickSuit outfit group).

These resources collectively define the outfit: OBJD (metadata), 3IDR (links),
CRES/SHPE/GMND/GMDC (mesh), TXMT/TXTR (material/texture).
"""

from __future__ import annotations
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package, KNOWN_TYPES  # noqa: E402

TARGET_GROUP = 0x7FB21ACD
GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"


# Resource type FourCC IDs (from simswiki) — extend our KNOWN map locally
EXTRA_TYPES = {
    0x49555366: "STR#",  # text list (covers 0x53545223 too)
    0xAC2950C1: "3IDR",
    0xE519C933: "CRES",
    0xFC6EB1F7: "SHPE",
    0x7BA3838C: "GMND",
    0xAC4F8687: "GMDC",
    0x49596978: "TXMT",
    0x1C4A276C: "TXTR",
    0xCAC4FC40: "TXTR_alt",
    0x4D533A52: "RsMp",
    0xC9C81B9B: "LAMB",
    0x49585324: "ANIM",
    0xCB4387A1: "CINE",
    0xE86B1EEF: "DIR ",
    0x856DDBAC: "JFIF",   # JPEG / image
}

for tid, name in EXTRA_TYPES.items():
    if tid not in KNOWN_TYPES:
        KNOWN_TYPES[tid] = name


if not GAME.exists():
    print(f"Install not found at {GAME}", file=sys.stderr)
    sys.exit(1)

# Collect from all objects.package files (since the OBJD lives there)
print(f"Scanning all packages for resources in group 0x{TARGET_GROUP:08X}\n")

per_package: dict[Path, list] = {}

for pkg_path in sorted(GAME.rglob("*.package")):
    rel = pkg_path.relative_to(GAME)
    try:
        pkg = read_package(pkg_path)
    except Exception:
        continue

    matches = [r for r in pkg.resources if r.group_id == TARGET_GROUP]
    if matches:
        per_package[rel] = matches

print(f"Found in {len(per_package)} packages.\n")

# Print first package in detail (they should all be similar)
for rel, matches in list(per_package.items())[:3]:
    print(f"=== {rel} — {len(matches)} resources ===")
    for r in matches:
        type_name = KNOWN_TYPES.get(r.type_id, f"{r.type_id:#010x}")
        print(f"  {type_name:12} instance=0x{r.instance_id:08X} ihi=0x{r.instance_hi:08X} size={r.length}")
    print()

# Summary across all
type_counts: dict[int, int] = {}
package_count = len(per_package)
for matches in per_package.values():
    for r in matches:
        type_counts[r.type_id] = type_counts.get(r.type_id, 0) + 1

print(f"=== Resource type histogram across {package_count} packages ===")
for tid, count in sorted(type_counts.items(), key=lambda x: -x[1]):
    type_name = KNOWN_TYPES.get(tid, f"{tid:#010x}")
    avg = count / package_count
    print(f"  {type_name:12} 0x{tid:08X}  total={count}  avg per pkg={avg:.1f}")
