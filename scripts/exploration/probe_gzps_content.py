"""Inspect GZPS 0x2C17B74A/0x6D8DB2A3 in Skins.package — find its 3IDR + sibling resources."""

from __future__ import annotations
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
SKINS = GAME / "Base" / "TSData" / "Res" / "Catalog" / "Skins" / "Skins.package"

TYPE_GZPS = 0xEBCF3E27
TYPE_3IDR = 0xAC506764
TARGET_GZPS_GROUP = 0x2C17B74A
TARGET_GZPS_INSTANCE = 0x6D8DB2A3


def parse_cpf(data: bytes) -> list[tuple[str, str, object]]:
    """Binary CPF parser (per chieltbest/dbpf's cpf module)."""
    out: list[tuple[str, str, object]] = []
    if len(data) < 10:
        return out
    if data[:4] == b"\xE0\x50\xE7\xCB":
        # Binary CPF
        pos = 4
        _version = struct.unpack_from("<H", data, pos)[0]; pos += 2
        count = struct.unpack_from("<I", data, pos)[0]; pos += 4

        TYPE_MAP = {
            0xEB61E4F7: "uint",
            0x0B8BEA18: "string",
            0xCBA908E1: "dword",
            0xABC78708: "float",
            0x0C264712: "bool",
            0x2CB1AC91: "float",
            0xCD4FE9A1: "int",
        }
        for _ in range(count):
            if pos + 8 > len(data):
                break
            type_code = struct.unpack_from("<I", data, pos)[0]; pos += 4
            name_len = struct.unpack_from("<I", data, pos)[0]; pos += 4
            if pos + name_len > len(data):
                break
            name = data[pos:pos + name_len].decode("latin1", errors="replace")
            pos += name_len
            kind = TYPE_MAP.get(type_code, f"0x{type_code:08X}")
            if kind == "string":
                if pos + 4 > len(data):
                    break
                slen = struct.unpack_from("<I", data, pos)[0]; pos += 4
                value: object = data[pos:pos + slen].decode("latin1", errors="replace")
                pos += slen
            elif kind == "bool":
                value = bool(data[pos]); pos += 1
            elif kind == "float":
                value = struct.unpack_from("<f", data, pos)[0]; pos += 4
            else:
                value = struct.unpack_from("<I", data, pos)[0]; pos += 4
            out.append((name, kind, value))
    elif data[:5] == b"<?xml":
        # XML CPF — return raw text (we don't need structured parsing for this probe)
        out.append(("__xml__", "raw", data.decode("latin1", errors="replace")))
    return out


pkg = read_package(SKINS)

# Find the target GZPS
target = None
for r in pkg.resources:
    if r.type_id == TYPE_GZPS and r.group_id == TARGET_GZPS_GROUP and r.instance_id == TARGET_GZPS_INSTANCE:
        target = r
        break

if not target:
    print(f"GZPS 0x{TARGET_GZPS_GROUP:08X}/0x{TARGET_GZPS_INSTANCE:08X} not found in Skins.package")
    sys.exit(1)

print(f"=== GZPS group=0x{target.group_id:08X} instance=0x{target.instance_id:08X} ===")
print(f"  raw size={target.length}, decompressed={'?' if not target.is_compressed else 'compressed'}")
data = target.data()
print(f"  data size after decompress: {len(data)}")
print(f"  first 16 bytes: {data[:16].hex()}")

props = parse_cpf(data)
print(f"\nCPF properties ({len(props)}):")
for name, kind, value in props:
    if name == "__xml__":
        print(f"  [XML payload — full text below]")
        print(value)
    else:
        display = f"0x{value:08X} ({value})" if isinstance(value, int) else repr(value)
        print(f"  {name:30} {kind:8} = {display}")

# Now find the matching 3IDR in the same group — convention: same group, same instance_id
print(f"\n=== Looking for 3IDR in same group ===")
for r in pkg.resources:
    if r.type_id == TYPE_3IDR and r.group_id == TARGET_GZPS_GROUP and r.instance_id == TARGET_GZPS_INSTANCE:
        print(f"  Found! group=0x{r.group_id:08X} instance=0x{r.instance_id:08X} size={r.length}")
        d = r.data()
        if d[:4] != b"\xEF\xBE\xAD\xDE":
            print(f"  ! magic mismatch: {d[:4].hex()}")
            break
        version = struct.unpack_from("<I", d, 4)[0]
        count = struct.unpack_from("<I", d, 8)[0]
        print(f"  version={version}, count={count}")
        TYPE_NAMES = {
            0xAC4F8687: "GMDC", 0xE519C933: "CRES", 0xEBCF3E27: "GZPS",
            0xFC6EB1F7: "SHPE", 0x7BA3838C: "GMND", 0x49596978: "TXMT",
            0x1C4A276C: "TXTR", 0xAC2950C1: "THUB", 0x53545223: "STR#",
        }
        entry_size = 16 if version >= 2 else 12
        for i in range(count):
            off = 12 + i * entry_size
            tid = struct.unpack_from("<I", d, off)[0]
            gid = struct.unpack_from("<I", d, off + 4)[0]
            iid = struct.unpack_from("<I", d, off + 8)[0]
            ihi = struct.unpack_from("<I", d, off + 12)[0] if version >= 2 else 0
            tname = TYPE_NAMES.get(tid, f"0x{tid:08X}")
            print(f"    [{i:2}] {tname:6} group=0x{gid:08X} instance=0x{iid:08X} ihi=0x{ihi:08X}")
        break
else:
    print("  Not found by simple instance match. Will try broader group scan.")
    for r in pkg.resources:
        if r.type_id == TYPE_3IDR and r.group_id == TARGET_GZPS_GROUP:
            print(f"  candidate 3IDR: instance=0x{r.instance_id:08X} size={r.length}")
