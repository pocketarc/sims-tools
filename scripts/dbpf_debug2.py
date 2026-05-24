"""Parse a CTSS with the pair structure (lang + name + desc), dump all entries."""
import sys, struct
sys.path.insert(0, "/Users/bruno/Life")
from sims2_dbpf import read_package, TYPE_CTSS

PKG = "/Users/bruno/Downloads/The Sims 2 Legacy Collection/Base/TSData/Res/Objects/objects.package"
pkg = read_package(PKG)

ctsses = pkg.by_type(TYPE_CTSS)
r = ctsses[0]
data = r.data()

pos = 64
fmt = struct.unpack_from("<H", data, pos)[0]; pos += 2
count = struct.unpack_from("<H", data, pos)[0]; pos += 2
print(f"format: {fmt:#x}, count: {count}")
print()

# Sims 2 language codes (from simswiki.info)
LANGS = {
    0x01: "English (US)", 0x02: "English (UK)", 0x03: "French", 0x04: "German",
    0x05: "Italian", 0x06: "Spanish", 0x07: "Dutch", 0x08: "Danish",
    0x09: "Swedish", 0x0A: "Norwegian", 0x0B: "Finnish", 0x0C: "Hebrew",
    0x0D: "Russian", 0x0E: "Portuguese (Brazilian)", 0x0F: "Japanese",
    0x10: "Polish", 0x11: "Simplified Chinese", 0x12: "Traditional Chinese",
    0x13: "Thai", 0x14: "Korean", 0x15: "Czech",
}

for i in range(count):
    if pos >= len(data): break
    lang = data[pos]; pos += 1
    end = data.find(b'\x00', pos)
    if end == -1: break
    name = data[pos:end].decode('utf-8', errors='replace')
    pos = end + 1
    end = data.find(b'\x00', pos)
    if end == -1: break
    desc = data[pos:end].decode('utf-8', errors='replace')
    pos = end + 1
    lang_name = LANGS.get(lang, f"?{lang:#x}")
    print(f"[{i:2}] lang={lang:#04x} ({lang_name})")
    print(f"     name: {name!r}")
    print(f"     desc: {desc!r}")
