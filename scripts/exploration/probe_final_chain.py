"""End-to-end Phase 0 verification: follow GZPS 3IDR → SHPE → GMND → GMDC,
also → TXMT → TXTR. Confirm we can locate and decompress the mesh + texture.

Refs to find:
  CRES  group=0x1C0532FA instance=0xFFEA69D1 ihi=0x5EAB5006
  SHPE  group=0x1C0532FA instance=0xFF1E5B6A ihi=0x5CB1A725
  TXMT  group=0x1C0532FA instance=0xFFB786C7 ihi=0x6F08805F
"""

from __future__ import annotations
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"

TYPE_3IDR = 0xAC506764
TYPE_SHPE = 0xFC6EB1F7
TYPE_GMND = 0x7BA3838C
TYPE_GMDC = 0xAC4F8687
TYPE_TXMT = 0x49596978
TYPE_TXTR = 0x1C4A276C
TYPE_CRES = 0xE519C933

TYPE_NAMES = {
    TYPE_3IDR: "3IDR", TYPE_SHPE: "SHPE", TYPE_GMND: "GMND",
    TYPE_GMDC: "GMDC", TYPE_TXMT: "TXMT", TYPE_TXTR: "TXTR", TYPE_CRES: "CRES",
}


def find_resource(targets: list[tuple[int, int, int, int]]) -> dict:
    """Sweep all .package files for the (type, group, instance, ihi) tuples."""
    out = {t: None for t in targets}
    for pkg_path in sorted(GAME.rglob("*.package")):
        try:
            pkg = read_package(pkg_path)
        except Exception:
            continue
        for r in pkg.resources:
            key = (r.type_id, r.group_id, r.instance_id, r.instance_hi)
            if key in out and out[key] is None:
                out[key] = (pkg_path, r)
        # Short-circuit if everything found
        if all(v is not None for v in out.values()):
            break
    return out


# Step 1: find SHPE
print("Step 1: looking up SHPE/CRES/TXMT (from GZPS's 3IDR)")
TARGETS = [
    (TYPE_SHPE, 0x1C0532FA, 0xFF1E5B6A, 0x5CB1A725),
    (TYPE_TXMT, 0x1C0532FA, 0xFFB786C7, 0x6F08805F),
    (TYPE_CRES, 0x1C0532FA, 0xFFEA69D1, 0x5EAB5006),
]
results = find_resource(TARGETS)
for key, hit in results.items():
    tid, gid, iid, ihi = key
    if hit:
        path, r = hit
        print(f"  {TYPE_NAMES[tid]} 0x{iid:08X}/0x{ihi:08X}: size={r.length} in {path.relative_to(GAME)}")
    else:
        print(f"  {TYPE_NAMES[tid]} 0x{iid:08X}/0x{ihi:08X}: NOT FOUND")

# Step 2: parse SHPE to find GMND
shpe_hit = results[TARGETS[0]]
if not shpe_hit:
    print("Cannot continue — SHPE missing")
    sys.exit(1)
shpe_path, shpe_r = shpe_hit
shpe_data = shpe_r.data()
print(f"\nStep 2: SHPE size after decompress = {len(shpe_data)}")
print(f"  first 64 bytes: {shpe_data[:64].hex()}")

# SHPE format: starts with cSGResource block which has a 3IDR-like reference table.
# Per chieltbest/dbpf: shape.rs — has a list of references.
# Let me dump more for inspection
print(f"  hex (first 256):")
for i in range(0, min(256, len(shpe_data)), 16):
    chunk = shpe_data[i:i + 16]
    hex_str = " ".join(f"{b:02x}" for b in chunk)
    ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
    print(f"    {i:04x}  {hex_str:48}  {ascii_str}")
