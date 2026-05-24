"""Find an OBJD for a known item, dump its bytes, hunt for the price."""
import sys, struct
sys.path.insert(0, "/Users/bruno/Life")
from sims2_dbpf import read_package, TYPE_CTSS, TYPE_OBJD, parse_ctss, english_strings

PKG = "/Users/bruno/Downloads/The Sims 2 Legacy Collection/Base/TSData/Res/Objects/objects.package"
pkg = read_package(PKG)

# Group OBJDs by group_id
objds_by_group = {}
for r in pkg.by_type(TYPE_OBJD):
    objds_by_group.setdefault(r.group_id, []).append(r)

# Find a CTSS for a known buy-mode object. Trash Compactor's known in-game cost is §375.
# Let me list a few CTSS+OBJD pairs.
ctsses = pkg.by_type(TYPE_CTSS)
shown = 0
for ctss in ctsses[:200]:
    parsed = parse_ctss(ctss.data())
    name, desc = english_strings(parsed)
    if not name or "Translation" in name or "batch" in name.lower():
        continue
    objds = objds_by_group.get(ctss.group_id, [])
    if not objds:
        continue
    objd = objds[0]
    d = objd.data()
    print(f"=== {name[:60]} (group={ctss.group_id:#x}) ===")
    print(f"  Desc: {(desc or '')[:80]}")
    print(f"  OBJD len: {len(d)}, hex around 0x40-0xA0:")
    # Hex dump bytes 0x40..0xA0
    for off in range(0x40, min(0xC0, len(d)), 16):
        hexstr = " ".join(f"{b:02x}" for b in d[off:off+16])
        ascii_ = "".join(chr(b) if 32 <= b < 127 else "." for b in d[off:off+16])
        print(f"   {off:04x}: {hexstr:<48}  {ascii_}")
    print()
    shown += 1
    if shown >= 4:
        break
