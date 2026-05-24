"""Locate and inspect the TXTR for 'afbodyslicksuit-red'."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package, TYPE_TXTR, extract_scenegraph_name  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
TARGET_NAME = "afbodyslicksuit-red"

# Sweep Sims3D first
sims3d = GAME / "Base" / "TSData" / "Res" / "Sims3D"
hits = []
for pkg_path in sorted(sims3d.glob("*.package")):
    try:
        pkg = read_package(pkg_path)
    except Exception:
        continue
    for r in pkg.resources:
        if r.type_id == TYPE_TXTR:
            try:
                data = r.data()
            except Exception:
                continue
            name = extract_scenegraph_name(data)
            if name == TARGET_NAME:
                hits.append((pkg_path, r, data))

if not hits:
    print(f"No TXTR with name {TARGET_NAME!r} in Sims3D, broadening sweep...")
    for pkg_path in sorted(GAME.rglob("*.package")):
        try:
            pkg = read_package(pkg_path)
        except Exception:
            continue
        for r in pkg.resources:
            if r.type_id == TYPE_TXTR:
                try:
                    data = r.data()
                except Exception:
                    continue
                name = extract_scenegraph_name(data)
                if name == TARGET_NAME:
                    hits.append((pkg_path, r, data))
                    break
        if hits:
            break

print(f"Found {len(hits)} matches.")
for pkg_path, r, data in hits[:1]:
    print(f"\n=== TXTR in {pkg_path.relative_to(GAME)} ===")
    print(f"  group=0x{r.group_id:08X} instance=0x{r.instance_id:08X} ihi=0x{r.instance_hi:08X}")
    print(f"  decompressed size: {len(data)} bytes")
    print(f"\n  hex (first 256 bytes):")
    for i in range(0, min(256, len(data)), 16):
        chunk = data[i:i + 16]
        hex_str = " ".join(f"{b:02x}" for b in chunk)
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"    {i:04x}  {hex_str:48}  {ascii_str}")
