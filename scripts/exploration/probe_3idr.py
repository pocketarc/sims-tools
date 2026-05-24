"""Parse the 3IDR resources in our outfit group and report what they reference.

3IDR format (from chieltbest/dbpf sim_outfits.rs):
    magic 0xDEADBEEF (u32 LE)
    version (u32)        — 1 = legacy (4-byte instance), 2 = v7.2 (8-byte instance)
    count (u32)
    count × Entry:
        type_id (u32)
        group_id (u32)
        instance_id (u32)
        instance_hi (u32, only if version == 2)
"""

from __future__ import annotations
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
PKG = GAME / "Base" / "TSData" / "Res" / "Objects" / "objects.package"
GROUP = 0x7FB21ACD
TYPE_3IDR = 0xAC506764

TYPE_NAMES = {
    0xAC4F8687: "GMDC",
    0xE519C933: "CRES",
    0xEBCF3E27: "GZPS",
    0xFC6EB1F7: "SHPE",
    0x7BA3838C: "GMND",
    0x49596978: "TXMT",
    0x1C4A276C: "TXTR",
    0xAC2950C1: "THUB",
    0x53545223: "STR#",
}


def parse_3idr(data: bytes) -> list[tuple[int, int, int, int]]:
    if data[:4] != b"\xEF\xBE\xAD\xDE":
        return []
    pos = 4
    version = struct.unpack_from("<I", data, pos)[0]; pos += 4
    count = struct.unpack_from("<I", data, pos)[0]; pos += 4
    entries = []
    entry_size = 16 if version >= 2 else 12
    for _ in range(count):
        if pos + entry_size > len(data):
            break
        type_id = struct.unpack_from("<I", data, pos)[0]
        group_id = struct.unpack_from("<I", data, pos + 4)[0]
        instance = struct.unpack_from("<I", data, pos + 8)[0]
        ihi = struct.unpack_from("<I", data, pos + 12)[0] if version >= 2 else 0
        entries.append((type_id, group_id, instance, ihi))
        pos += entry_size
    return entries


pkg = read_package(PKG)
for r in pkg.resources:
    if r.group_id != GROUP or r.type_id != TYPE_3IDR:
        continue
    data = r.data()
    print(f"=== 3IDR instance 0x{r.instance_id:08X} ({len(data)} bytes) ===")
    entries = parse_3idr(data)
    print(f"  {len(entries)} entries:")
    for i, (tid, gid, iid, ihi) in enumerate(entries):
        tname = TYPE_NAMES.get(tid, f"0x{tid:08X}")
        print(f"    [{i:2}] {tname:6} group=0x{gid:08X} instance=0x{iid:08X} ihi=0x{ihi:08X}")
    print()
