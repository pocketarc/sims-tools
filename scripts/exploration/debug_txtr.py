"""Debug TXTR parsing by stepping through manually."""

from __future__ import annotations
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package, TYPE_TXTR, _read_u32, _read_big_string  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
PKG = GAME / "Base/TSData/Res/Sims3D/Sims07.package"
TARGET = (TYPE_TXTR, 0x1C0532FA, 0xFFE823DD, 0x9495DE18)

pkg = read_package(PKG)
for r in pkg.resources:
    if (r.type_id, r.group_id, r.instance_id, r.instance_hi) == TARGET:
        data = r.data()
        print(f"TXTR raw size: {r.length}, decompressed: {len(data)}")
        print(f"\nFirst 64 bytes:")
        for i in range(0, 64, 16):
            chunk = data[i:i + 16]
            hex_str = " ".join(f"{b:02x}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            print(f"  {i:04x}  {hex_str:48}  {ascii_str}")

        pos = 0
        if data[:4] == b"\x01\x00\xff\xff":
            print(f"\nResourceVersion magic at 0x00")
            pos = 4
        link_count = _read_u32(data, pos); pos += 4
        print(f"link_count = {link_count}")
        pos += link_count * 16
        item_count = _read_u32(data, pos); pos += 4
        print(f"item_count = {item_count}")
        pos += item_count * 4

        entry_name, pos = _read_big_string(data, pos)
        print(f"entry_name = {entry_name!r}")
        entry_type = _read_u32(data, pos); pos += 4
        print(f"entry_type = 0x{entry_type:08X}")
        version = _read_u32(data, pos); pos += 4
        print(f"entry_version = {version}")

        sg, pos = _read_big_string(data, pos)
        print(f"sg_marker = {sg!r}")
        block_id = _read_u32(data, pos); pos += 4
        sg_ver = _read_u32(data, pos); pos += 4
        print(f"block_id={block_id}, sg_version={sg_ver}")
        txtr_name, pos = _read_big_string(data, pos)
        print(f"txtr_name = {txtr_name!r}")

        width = _read_u32(data, pos); pos += 4
        height = _read_u32(data, pos); pos += 4
        fmt = _read_u32(data, pos); pos += 4
        mip_levels = _read_u32(data, pos); pos += 4
        purpose = struct.unpack_from("<f", data, pos)[0]; pos += 4
        num_textures = _read_u32(data, pos); pos += 4
        unknown = _read_u32(data, pos); pos += 4
        print(f"\nwidth={width}, height={height}, format={fmt}, mip_levels={mip_levels}")
        print(f"purpose={purpose}, num_textures={num_textures}, unknown=0x{unknown:08X}")

        if version == 9:
            name2, pos = _read_big_string(data, pos)
            print(f"file_name_repeat = {name2!r}")
            per_tex_mips = _read_u32(data, pos); pos += 4
            print(f"per_tex_mips = {per_tex_mips}")
        else:
            per_tex_mips = mip_levels
            print(f"using mip_levels={mip_levels}")

        print(f"\npos before mips: 0x{pos:x}")
        print(f"next 32 bytes:")
        for i in range(pos, min(pos + 32, len(data)), 16):
            chunk = data[i:i + 16]
            hex_str = " ".join(f"{b:02x}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            print(f"  {i:04x}  {hex_str:48}  {ascii_str}")

        # Now manually read mip entries
        for mi in range(per_tex_mips):
            if pos >= len(data):
                print(f"  mip {mi}: out of data at pos 0x{pos:x}")
                break
            magic = data[pos]; pos += 1
            print(f"  mip {mi}: magic=0x{magic:02x}")
            if magic == 0:
                n = _read_u32(data, pos); pos += 4
                print(f"    embedded, {n} bytes")
                pos += n
            elif magic == 1:
                name, pos = _read_big_string(data, pos)
                print(f"    LIFO file: {name!r}")
            else:
                print(f"    UNKNOWN magic, stopping")
                break

        print(f"\nfinal pos: 0x{pos:x} (file size 0x{len(data):x})")
        # Read creator_id
        if pos + 4 <= len(data):
            creator = _read_u32(data, pos); pos += 4
            print(f"creator_id = 0x{creator:08X}")
        break
