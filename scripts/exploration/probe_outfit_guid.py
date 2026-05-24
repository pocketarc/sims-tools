"""Probe: find OBJD with GUID 0x0DCC7C4D across all packages.

Walks every .package, parses every OBJD (no CTSS filter, unlike sims2_extract_all.py),
and reports any whose internal GUID matches the target.
"""

from __future__ import annotations
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package, TYPE_OBJD, parse_objd  # noqa: E402

TARGET_GUID = 0x0DCC7C4D
GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"

if not GAME.exists():
    print(f"Install not found at {GAME}", file=sys.stderr)
    sys.exit(1)

print(f"Scanning OBJDs for GUID 0x{TARGET_GUID:08X}\n")

scanned = 0
hits = 0
for pkg_path in sorted(GAME.rglob("*.package")):
    rel = pkg_path.relative_to(GAME)
    try:
        pkg = read_package(pkg_path)
    except Exception as e:
        print(f"  ! failed {rel}: {e}", file=sys.stderr)
        continue

    objds = pkg.by_type(TYPE_OBJD)
    if not objds:
        continue
    scanned += len(objds)
    print(f"  {rel}: {len(objds)} OBJDs", file=sys.stderr)

    for r in objds:
        try:
            data = r.data()
        except Exception:
            continue
        if len(data) < 0x70:
            continue
        guid = struct.unpack_from("<I", data, 0x5C)[0]
        if guid != TARGET_GUID:
            continue

        # Filename (offset 0..63)
        filename = data[0:64].rstrip(b"\x00").decode("latin1", errors="replace")
        # Version (uint16 at 0x40)
        version = struct.unpack_from("<H", data, 0x40)[0]
        # Object type code (uint16) — varies by OBJD version
        # Try common offsets: 0x42 (legacy), or just dump first 0x80 bytes
        hits += 1
        print(f"\n=== HIT {hits} ===")
        print(f"  package:  {rel}")
        print(f"  group:    0x{r.group_id:08X}")
        print(f"  instance: 0x{r.instance_id:08X} (ihi=0x{r.instance_hi:08X})")
        print(f"  size:     {r.length} (decompressed {len(data)})")
        print(f"  filename: {filename!r}")
        print(f"  version:  0x{version:04X} ({version})")
        # Dump first 256 bytes in hex for inspection
        print(f"  hex (first 128 bytes):")
        for i in range(0, min(128, len(data)), 16):
            chunk = data[i:i+16]
            hex_str = " ".join(f"{b:02x}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            print(f"    {i:04x}  {hex_str:48}  {ascii_str}")

print(f"\nScanned {scanned} OBJDs across {sum(1 for _ in GAME.rglob('*.package'))} packages, {hits} hits.")
