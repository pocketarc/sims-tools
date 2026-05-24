"""Find GMND + GMDC by name in Sims3D packages.

SHPE referenced the GMND as 'afBodySlickSuit_tslocator_gmnd'. The GMND in turn
should reference the GMDC by name. We scan Sims3D packages for GMND/GMDC
resources whose body contains the matching name string.
"""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
SIMS3D = GAME / "Base" / "TSData" / "Res" / "Sims3D"

TYPE_GMND = 0x7BA3838C
TYPE_GMDC = 0xAC4F8687

NAME_GMND = b"afBodySlickSuit_tslocator_gmnd"

for pkg_path in sorted(SIMS3D.glob("*.package")):
    try:
        pkg = read_package(pkg_path)
    except Exception as e:
        print(f"  ! {pkg_path.name}: {e}", file=sys.stderr)
        continue

    gmnds = [r for r in pkg.resources if r.type_id == TYPE_GMND]
    for r in gmnds:
        try:
            data = r.data()
        except Exception:
            continue
        if NAME_GMND not in data:
            continue
        print(f"=== GMND match in {pkg_path.relative_to(GAME)} ===")
        print(f"  group=0x{r.group_id:08X} instance=0x{r.instance_id:08X} ihi=0x{r.instance_hi:08X}")
        print(f"  raw size={r.length}, decompressed={len(data)}")
        # Dump some context around the name
        idx = data.find(NAME_GMND)
        start = max(0, idx - 32)
        end = min(len(data), idx + len(NAME_GMND) + 256)
        print(f"  name found at offset 0x{idx:x}")
        print(f"  hex around (offset 0x{start:x}..0x{end:x}):")
        for i in range(start, end, 16):
            chunk = data[i:i + 16]
            hex_str = " ".join(f"{b:02x}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            print(f"    {i:04x}  {hex_str:48}  {ascii_str}")
        break  # one is enough

# Also look for GMDC referencing the same suit
print(f"\n=== Now scanning for GMDC with 'SlickSuit' in body ===")
for pkg_path in sorted(SIMS3D.glob("*.package")):
    try:
        pkg = read_package(pkg_path)
    except Exception:
        continue
    gmdcs = [r for r in pkg.resources if r.type_id == TYPE_GMDC]
    for r in gmdcs:
        try:
            data = r.data()
        except Exception:
            continue
        if b"SlickSuit" not in data:
            continue
        print(f"  GMDC in {pkg_path.name}: group=0x{r.group_id:08X} instance=0x{r.instance_id:08X} ihi=0x{r.instance_hi:08X} size={len(data)}")
        # Show first 64 bytes
        print(f"    hex: {data[:64].hex()}")
        # Find first occurrence of SlickSuit
        idx = data.find(b"SlickSuit")
        if idx >= 0:
            ctx_start = max(0, idx - 32)
            ctx_end = min(len(data), idx + 64)
            print(f"    name context @ 0x{idx:x}: {data[ctx_start:ctx_end].decode('latin1', errors='replace')!r}")
        # Just first match per package
        break
