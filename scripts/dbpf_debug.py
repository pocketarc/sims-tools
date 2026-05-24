"""Debug helper: dump the first CTSS resource raw bytes for format analysis."""
import sys
sys.path.insert(0, "/Users/bruno/Life")
from sims2_dbpf import read_package, TYPE_CTSS, TYPE_OBJD

PKG = "/Users/bruno/Downloads/The Sims 2 Legacy Collection/Base/TSData/Res/Objects/objects.package"
pkg = read_package(PKG)

ctsses = pkg.by_type(TYPE_CTSS)
objds = pkg.by_type(TYPE_OBJD)
print(f"Total resources: {len(pkg.resources)}")
print(f"CTSS resources: {len(ctsses)}")
print(f"OBJD resources: {len(objds)}")
print(f"Compressed CTSSes: {sum(1 for r in ctsses if r.is_compressed)}")
print()

# Look at the first CTSS
r = ctsses[0]
print(f"CTSS #0: group={r.group_id:#x}, instance={r.instance_id:#x}, len={r.length}, compressed={r.is_compressed}, comp_size={r.compressed_length}")
data = r.data()
print(f"Decompressed length: {len(data)}")
print()
print("First 256 bytes (hex + ASCII):")
for i in range(0, min(256, len(data)), 16):
    hexstr = " ".join(f"{b:02x}" for b in data[i:i+16])
    asciistr = "".join(chr(b) if 32 <= b < 127 else "." for b in data[i:i+16])
    print(f"  {i:04x}: {hexstr:<48}  {asciistr}")
print()
print("Filename (first 64 bytes as ASCII):")
print("  " + repr(data[:64].rstrip(b"\x00")))
print()
print(f"Bytes 64-68 (format code?): {data[64:68].hex()} ({int.from_bytes(data[64:66], 'little')} as u16, {int.from_bytes(data[64:68], 'little')} as u32)")
print(f"Bytes 68-72: {data[68:72].hex()}")
print(f"Bytes 72-80: {data[72:80].hex()}")
print()

# Look at the first OBJD too
r2 = objds[0]
print(f"OBJD #0: group={r2.group_id:#x}, instance={r2.instance_id:#x}, len={r2.length}, compressed={r2.is_compressed}")
d2 = r2.data()
print(f"Decompressed length: {len(d2)}")
print("First 256 bytes:")
for i in range(0, min(256, len(d2)), 16):
    hexstr = " ".join(f"{b:02x}" for b in d2[i:i+16])
    asciistr = "".join(chr(b) if 32 <= b < 127 else "." for b in d2[i:i+16])
    print(f"  {i:04x}: {hexstr:<48}  {asciistr}")
