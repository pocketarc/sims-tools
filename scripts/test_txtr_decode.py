"""Parse and decode the SlickSuit TXTR using our pure-Python DXT decoder. Output as PNG."""

from __future__ import annotations
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import (  # noqa: E402
    read_package,
    parse_txtr,
    decode_dxt,
    TYPE_TXTR,
    TXTR_FMT_DXT1, TXTR_FMT_DXT3, TXTR_FMT_DXT5,
    TXTR_FMT_RAW_ARGB32, TXTR_FMT_RAW_RGB24,
)

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
PKG = GAME / "Base/TSData/Res/Sims3D/Sims07.package"
TARGET = (TYPE_TXTR, 0x1C0532FA, 0xFFE823DD, 0x9495DE18)

pkg = read_package(PKG)
for r in pkg.resources:
    if (r.type_id, r.group_id, r.instance_id, r.instance_hi) == TARGET:
        txtr = parse_txtr(r.data())
        if txtr is None:
            print("Parse failed")
            sys.exit(1)
        print(f"Name: {txtr.name!r}")
        print(f"Full size: {txtr.width}x{txtr.height}")
        print(f"Extracted: {txtr.extracted_width}x{txtr.extracted_height}")
        print(f"Format: {txtr.format}")
        print(f"Largest mip: {len(txtr.largest_mip_data)} bytes")

        if txtr.format in (TXTR_FMT_DXT1, TXTR_FMT_DXT3, TXTR_FMT_DXT5):
            rgba = decode_dxt(txtr.largest_mip_data, txtr.extracted_width, txtr.extracted_height, txtr.format)
            img = Image.frombytes("RGBA", (txtr.extracted_width, txtr.extracted_height), rgba)
            out = Path(__file__).resolve().parent.parent / "data/outfits/0x0DCC7C4D_texture.png"
            img.save(out)
            print(f"Wrote → {out.relative_to(Path(__file__).resolve().parent.parent)}")
        else:
            print(f"Unsupported format {txtr.format}")
            sys.exit(1)
        break
