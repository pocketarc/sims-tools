"""Probe: dump the BHAV at instance 0x1000 in group 0x7FB21ACD.

Also dump the OBJD body and OBJf in the same group — to figure out how the
outfit OBJD refers to its body-model name/string.
"""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
PKG = GAME / "Base" / "TSData" / "Res" / "Objects" / "objects.package"
GROUP = 0x7FB21ACD

TYPE_BHAV = 0x42484156
TYPE_OBJF = 0x4F424A66
TYPE_OBJD = 0x4F424A44
TYPE_NREF = 0x4E524546
TYPE_STR  = 0x53545223
TYPE_TPRP = 0xAC598EAC
TYPE_TTAB = 0xAC506764


def hexdump(data: bytes, prefix: str = "    "):
    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        hex_str = " ".join(f"{b:02x}" for b in chunk)
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"{prefix}{i:04x}  {hex_str:48}  {ascii_str}")


pkg = read_package(PKG)
group_resources = [r for r in pkg.resources if r.group_id == GROUP]
print(f"Group 0x{GROUP:08X} has {len(group_resources)} resources\n")

# Look at the OBJD body in full
for r in group_resources:
    if r.type_id == TYPE_OBJD:
        data = r.data()
        print(f"=== OBJD (instance 0x{r.instance_id:08X}, {len(data)} bytes decompressed) ===")
        hexdump(data)
        print()

# NREF — name reference
for r in group_resources:
    if r.type_id == TYPE_NREF:
        data = r.data()
        print(f"=== NREF (instance 0x{r.instance_id:08X}, {len(data)} bytes) ===")
        print(f"  text: {data.rstrip(chr(0).encode())!r}")
        hexdump(data)
        print()

# BHAV at 0x1000
for r in group_resources:
    if r.type_id == TYPE_BHAV:
        data = r.data()
        print(f"=== BHAV (instance 0x{r.instance_id:08X}, {len(data)} bytes) ===")
        hexdump(data)
        print()

# OBJF
for r in group_resources:
    if r.type_id == TYPE_OBJF:
        data = r.data()
        print(f"=== OBJf (instance 0x{r.instance_id:08X}, {len(data)} bytes) ===")
        hexdump(data)
        print()

# TPRPs and TTABs (the 4 interaction trees)
for r in group_resources:
    if r.type_id in (TYPE_TPRP, TYPE_TTAB):
        data = r.data()
        type_name = "TPRP" if r.type_id == TYPE_TPRP else "TTAB"
        print(f"=== {type_name} (instance 0x{r.instance_id:08X}, {len(data)} bytes) ===")
        # Trim and just show the readable bits
        # TPRP is mostly text-y for parameter names
        hexdump(data[:min(256, len(data))])
        print()
