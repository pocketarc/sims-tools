"""Dump the full GMND body to find the GMDC reference."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package, TYPE_GMND  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"

pkg = read_package(GAME / "Base/TSData/Res/Sims3D/Sims04.package")
for r in pkg.resources:
    if r.type_id == TYPE_GMND and r.instance_id == 0xFF51963B and r.instance_hi == 0x5475C547:
        data = r.data()
        print(f"GMND size: {len(data)}")
        print("--- full hex ---")
        for i in range(0, len(data), 16):
            chunk = data[i:i + 16]
            hex_str = " ".join(f"{b:02x}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            print(f"  {i:04x}  {hex_str:48}  {ascii_str}")
        # Look for any 4-byte int that could be a GMDC type ID (0xAC4F8687)
        target = (0xAC4F8687).to_bytes(4, "little")
        idx = data.find(target)
        print(f"\nGMDC type ID byte pattern at offset: 0x{idx:x}" if idx >= 0 else "\nNo GMDC type ID found in body")

        # Also try searching for "gmdc" (lowercase) — GMDC names might be elsewhere
        gmdc_pos = data.find(b"gmdc")
        print(f"'gmdc' string at offset: 0x{gmdc_pos:x}" if gmdc_pos >= 0 else "No 'gmdc' string found")
        break
