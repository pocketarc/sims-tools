"""Inspect TXMT (Material Definition) for SlickSuit — find its texture name."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package, TYPE_TXMT, _read_u32, _read_big_string  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
PKG = GAME / "Base/TSData/Res/Sims3D/Sims02.package"
TARGET = (TYPE_TXMT, 0x1C0532FA, 0xFFB786C7, 0x6F08805F)

pkg = read_package(PKG)
for r in pkg.resources:
    if (r.type_id, r.group_id, r.instance_id, r.instance_hi) == TARGET:
        data = r.data()
        print(f"TXMT size: {len(data)}")

        pos = 0
        # Skip ResourceVersion magic + link_count + (links) + item_count + index
        if data[:4] == b"\x01\x00\xff\xff":
            pos = 4
        link_count = _read_u32(data, pos); pos += 4
        pos += link_count * 16
        item_count = _read_u32(data, pos); pos += 4
        pos += item_count * 4

        # Entry: name BigString + type_id u32 + version u32
        _entry_name, pos = _read_big_string(data, pos)
        _entry_type = _read_u32(data, pos); pos += 4
        version = _read_u32(data, pos); pos += 4

        # FileName: cSGResource + block_id u32 + version u32 + name BigString
        sg, pos = _read_big_string(data, pos)
        pos += 8  # block_id + version
        txmt_name, pos = _read_big_string(data, pos)
        print(f"TXMT name: {txmt_name!r}")

        # material_description + material_type
        desc, pos = _read_big_string(data, pos)
        mat_type, pos = _read_big_string(data, pos)
        print(f"Description: {desc!r}")
        print(f"Material type: {mat_type!r}")

        # property_count + properties (name, value) pairs
        prop_count = _read_u32(data, pos); pos += 4
        print(f"\n{prop_count} properties:")
        for _ in range(prop_count):
            name, pos = _read_big_string(data, pos)
            value, pos = _read_big_string(data, pos)
            print(f"  {name:35} = {value!r}")

        # If version > 8: additional names
        if version > 8:
            extra_count = _read_u32(data, pos); pos += 4
            print(f"\n{extra_count} extra names:")
            for _ in range(extra_count):
                name, pos = _read_big_string(data, pos)
                print(f"  {name!r}")
        break
