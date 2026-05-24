"""DBPF reader for The Sims 2 packages.

Targets only the catalog metadata we need for sims2.db backfill:
- CTSS (Catalog Description String Set): in-game name + flavor text per language
- OBJD (Object Data): price (Simoleons), motive deltas, object GUID
- MMAT (Material Override): one per recolor → counted to derive num_colours

DBPF format reference: https://simswiki.info/wiki.php?title=DBPF
QFS/RefPack decompression: https://simswiki.info/wiki.php?title=DBPF_Compression
"""

from __future__ import annotations
import struct
import sys
import json
from dataclasses import dataclass, field
from pathlib import Path


DBPF_MAGIC = b"DBPF"

# FourCC resource type IDs (as 32-bit ints, little-endian byte order in the file)
TYPE_OBJD = 0x4F424A44  # Object Data
TYPE_CTSS = 0x43545353  # Catalog Description String Set
TYPE_STR  = 0x53545223  # Text List (generic strings)
TYPE_MMAT = 0x4DAB4E9E  # Material Override (corrected: this is the actual ID Sims 2 uses)
TYPE_GZPS = 0xEBCF3E27  # Property Set (also used for recolor info)
TYPE_COMPDIR = 0xE86B1EEF  # CompDIR — lists compressed resources

# Scenegraph resource types — used by the outfit extractor.
# IDs cross-checked against chieltbest/dbpf's filetypes.rs (GPL-3; read as reference, not linked).
TYPE_3IDR = 0xAC506764  # ID Reference File (TGI4 lookup table)
TYPE_CRES = 0xE519C933  # Creation Resource (scene node + rig)
TYPE_SHPE = 0xFC6EB1F7  # Shape (mesh wrapper, lists material subsets)
TYPE_GMND = 0x7BA3838C  # Geometric Node (transform + GMDC reference)
TYPE_GMDC = 0xAC4F8687  # Geometric Data Container (vertices, faces, UVs)
TYPE_TXMT = 0x49596978  # Material Definition (texture references)
TYPE_TXTR = 0x1C4A276C  # Texture Resource (DDS / raw bitmap)
TYPE_THUB = 0xAC2950C1  # Thumbnail

ENGLISH_LANG_ID = 0x01

# Resource type FourCC values for compressed-resource detection
KNOWN_TYPES = {
    TYPE_OBJD: "OBJD",
    TYPE_CTSS: "CTSS",
    TYPE_STR:  "STR#",
    TYPE_MMAT: "MMAT",
    TYPE_GZPS: "GZPS",
    TYPE_COMPDIR: "DIR ",
    TYPE_3IDR: "3IDR",
    TYPE_CRES: "CRES",
    TYPE_SHPE: "SHPE",
    TYPE_GMND: "GMND",
    TYPE_GMDC: "GMDC",
    TYPE_TXMT: "TXMT",
    TYPE_TXTR: "TXTR",
    TYPE_THUB: "THUB",
}


@dataclass
class Resource:
    type_id: int
    group_id: int
    instance_id: int
    instance_hi: int
    offset: int
    length: int
    compressed_length: int = 0  # 0 means uncompressed
    _raw: bytes = b""

    @property
    def is_compressed(self) -> bool:
        return self.compressed_length > 0

    @property
    def type_str(self) -> str:
        return KNOWN_TYPES.get(self.type_id, f"{self.type_id:#010x}")

    def data(self) -> bytes:
        # If compressed, decompress on access
        if self.is_compressed:
            return qfs_decompress(self._raw)
        return self._raw


@dataclass
class Package:
    path: Path
    header: dict
    resources: list[Resource] = field(default_factory=list)

    def by_type(self, type_id: int) -> list[Resource]:
        return [r for r in self.resources if r.type_id == type_id]


def read_package(path: str | Path) -> Package:
    path = Path(path)
    with open(path, "rb") as f:
        blob = f.read()

    if blob[:4] != DBPF_MAGIC:
        raise ValueError(f"Not a DBPF file: {path}")

    # Header is 96 bytes; offsets per simswiki.info/DBPF (Sims 2 uses 1.1, index 7.1 or 7.2)
    major        = struct.unpack_from("<I", blob, 0x04)[0]
    minor        = struct.unpack_from("<I", blob, 0x08)[0]
    index_major  = struct.unpack_from("<I", blob, 0x20)[0]
    index_count  = struct.unpack_from("<I", blob, 0x24)[0]
    index_offset = struct.unpack_from("<I", blob, 0x28)[0]
    index_size   = struct.unpack_from("<I", blob, 0x2C)[0]
    index_minor  = struct.unpack_from("<I", blob, 0x3C)[0]

    header = {
        "major": major, "minor": minor,
        "index_major": index_major, "index_minor": index_minor,
        "index_count": index_count,
        "index_offset": index_offset, "index_size": index_size,
    }

    # Index entry size: v1 = 5×u32 = 20 bytes; v2 = 6×u32 = 24 bytes (adds instance_hi)
    entry_size = 24 if index_minor >= 2 else 20
    expected = entry_size * index_count
    if index_size and index_size != expected:
        # Some packages report index_size that includes alignment; tolerate mismatch
        pass

    resources: list[Resource] = []
    for i in range(index_count):
        off = index_offset + i * entry_size
        type_id     = struct.unpack_from("<I", blob, off + 0)[0]
        group_id    = struct.unpack_from("<I", blob, off + 4)[0]
        instance_id = struct.unpack_from("<I", blob, off + 8)[0]
        if index_minor >= 2:
            instance_hi = struct.unpack_from("<I", blob, off + 12)[0]
            r_offset    = struct.unpack_from("<I", blob, off + 16)[0]
            r_length    = struct.unpack_from("<I", blob, off + 20)[0]
        else:
            instance_hi = 0
            r_offset    = struct.unpack_from("<I", blob, off + 12)[0]
            r_length    = struct.unpack_from("<I", blob, off + 16)[0]
        resources.append(Resource(
            type_id=type_id, group_id=group_id,
            instance_id=instance_id, instance_hi=instance_hi,
            offset=r_offset, length=r_length,
        ))

    # CompDIR lists which resources are QFS-compressed and their uncompressed sizes
    compdir = next((r for r in resources if r.type_id == TYPE_COMPDIR), None)
    compdir_entries: dict[tuple[int, int, int, int], int] = {}
    if compdir:
        cd_data = blob[compdir.offset:compdir.offset + compdir.length]
        # CompDIR entries are 16 bytes each (v1) or 20 bytes (v2)
        cd_entry_size = 20 if index_minor >= 2 else 16
        for i in range(0, len(cd_data), cd_entry_size):
            if i + cd_entry_size > len(cd_data):
                break
            t  = struct.unpack_from("<I", cd_data, i + 0)[0]
            g  = struct.unpack_from("<I", cd_data, i + 4)[0]
            iid = struct.unpack_from("<I", cd_data, i + 8)[0]
            if cd_entry_size == 20:
                ihi = struct.unpack_from("<I", cd_data, i + 12)[0]
                usize = struct.unpack_from("<I", cd_data, i + 16)[0]
            else:
                ihi = 0
                usize = struct.unpack_from("<I", cd_data, i + 12)[0]
            compdir_entries[(t, g, iid, ihi)] = usize

    # Load resource raw bytes; mark compression status
    for r in resources:
        r._raw = blob[r.offset:r.offset + r.length]
        key = (r.type_id, r.group_id, r.instance_id, r.instance_hi)
        if key in compdir_entries:
            r.compressed_length = compdir_entries[key]

    return Package(path=path, header=header, resources=resources)


def write_package(pkg: Package, out_path: str | Path) -> None:
    """Serialize a Package as DBPF v1.1 with index v7.2.

    Resources are written uncompressed regardless of source compression, and
    any CompDIR resource from the source is skipped — a stale CompDIR would
    list compressed entries that no longer exist.
    """
    out_path = Path(out_path)

    header = bytearray(96)
    header[0:4] = DBPF_MAGIC
    struct.pack_into("<I", header, 0x04, 1)   # major version
    struct.pack_into("<I", header, 0x08, 1)   # minor version
    struct.pack_into("<I", header, 0x20, 7)   # index major
    struct.pack_into("<I", header, 0x3C, 2)   # index minor (v7.2 → 24-byte entries)

    body_parts: list[bytes] = []
    entries: list[tuple[int, int, int, int, int, int]] = []
    cursor = 96

    for r in pkg.resources:
        if r.type_id == TYPE_COMPDIR:
            continue
        data = r.data()
        entries.append((r.type_id, r.group_id, r.instance_id, r.instance_hi, cursor, len(data)))
        body_parts.append(data)
        cursor += len(data)

    index_offset = cursor
    index_count = len(entries)
    index_size = index_count * 24

    struct.pack_into("<I", header, 0x24, index_count)
    struct.pack_into("<I", header, 0x28, index_offset)
    struct.pack_into("<I", header, 0x2C, index_size)

    with open(out_path, "wb") as f:
        f.write(header)
        for chunk in body_parts:
            f.write(chunk)
        for (t, g, i, ih, off, ln) in entries:
            f.write(struct.pack("<IIIIII", t, g, i, ih, off, ln))


def qfs_decompress(data: bytes) -> bytes:
    """Decompress QFS/RefPack-encoded bytes (used inside DBPF resources).

    Format:
        [compressed_size? 4 bytes if flag set] [signature 2 bytes: 0x10 0xFB]
        [uncompressed_size 3 bytes BE] [commands...]

    The signature high byte may have flag 0x80 set to indicate a leading
    4-byte compressed size field. Sims 2 typically omits this.
    """
    if len(data) < 5:
        raise ValueError("Compressed data too short")

    pos = 0
    # Optional 4-byte compressed-size prefix
    flag = data[0]
    if (flag & 0xFE) == 0x10 and data[1] == 0xFB:
        # No leading size prefix
        sig_offset = 0
    elif len(data) >= 9 and data[4] == 0x10 and data[5] == 0xFB:
        sig_offset = 4
    else:
        # No recognized header — treat as already-uncompressed
        return data

    pos = sig_offset
    sig_byte = data[pos]
    pos += 2  # skip the 2-byte signature
    # 3-byte big-endian uncompressed size
    usize = (data[pos] << 16) | (data[pos+1] << 8) | data[pos+2]
    pos += 3

    out = bytearray(usize)
    opos = 0

    while pos < len(data) and opos < usize:
        cc = data[pos]; pos += 1

        if cc < 0x80:
            # 2-byte op: copy_in 0-3 bytes verbatim, copy_back 3-10 from buffer
            cc2 = data[pos]; pos += 1
            n_in = cc & 0x03
            n_bk = ((cc & 0x1C) >> 2) + 3
            offset_back = ((cc & 0x60) << 3) + cc2 + 1
            out[opos:opos+n_in] = data[pos:pos+n_in]
            opos += n_in; pos += n_in
            for _ in range(n_bk):
                out[opos] = out[opos - offset_back]
                opos += 1

        elif cc < 0xC0:
            # 3-byte op: copy_in 0-3, copy_back 4-67, offset 1-16384
            cc2 = data[pos]; pos += 1
            cc3 = data[pos]; pos += 1
            n_in = (cc2 & 0xC0) >> 6
            n_bk = (cc & 0x3F) + 4
            offset_back = ((cc2 & 0x3F) << 8) + cc3 + 1
            out[opos:opos+n_in] = data[pos:pos+n_in]
            opos += n_in; pos += n_in
            for _ in range(n_bk):
                out[opos] = out[opos - offset_back]
                opos += 1

        elif cc < 0xE0:
            # 4-byte op: copy_in 0-3, copy_back 5-1028, offset 1-131072
            cc2 = data[pos]; pos += 1
            cc3 = data[pos]; pos += 1
            cc4 = data[pos]; pos += 1
            n_in = cc & 0x03
            n_bk = ((cc & 0x0C) << 6) + cc4 + 5
            offset_back = ((cc & 0x10) << 12) + (cc2 << 8) + cc3 + 1
            out[opos:opos+n_in] = data[pos:pos+n_in]
            opos += n_in; pos += n_in
            for _ in range(n_bk):
                out[opos] = out[opos - offset_back]
                opos += 1

        elif cc < 0xFC:
            # 1-byte op: copy_in 4-112 (multiples of 4) verbatim, no back-copy
            n_in = ((cc & 0x1F) + 1) * 4
            out[opos:opos+n_in] = data[pos:pos+n_in]
            opos += n_in; pos += n_in

        else:
            # Terminator op: copy_in 0-3 verbatim
            n_in = cc & 0x03
            out[opos:opos+n_in] = data[pos:pos+n_in]
            opos += n_in; pos += n_in
            break

    return bytes(out[:opos])


def parse_ctss(data: bytes) -> dict[int, list[str]]:
    """Parse a CTSS (Catalog Description) resource.

    Actual Sims 2 layout (verified empirically against Legacy Collection):
        offset 0x00: filename, 64 bytes ASCII null-padded (often all zeros)
        offset 0x40: format code (uint16) — typically 0xFFFD
        offset 0x42: total entry count (uint16) — usually 2× number of languages
        repeated 'count' times:
          - language_id (uint8): 0x01=EN-US, 0x02=EN-UK, 0x03=FR, 0x04=DE, ...
          - null-terminated UTF-8 string
          - null-terminated UTF-8 string (almost always a placeholder like
            "Sims2 - Needs Translation - batch1" — appears unused in practice)

    Each language has TWO entries: the first entry's string is the name, the
    second's string is the description. Both share the same language_id.

    Returns dict mapping language_id → list of strings in order. For EN-US,
    [strings[0], strings[1]] = (name, description).
    """
    if len(data) < 68:
        return {}

    pos = 64
    _fmt_code = struct.unpack_from("<H", data, pos)[0]; pos += 2
    count = struct.unpack_from("<H", data, pos)[0]; pos += 2

    by_lang: dict[int, list[str]] = {}
    for _ in range(count):
        if pos >= len(data):
            break
        lang_id = data[pos]; pos += 1

        end = data.find(b"\x00", pos)
        if end == -1:
            break
        primary = data[pos:end].decode("utf-8", errors="replace")
        pos = end + 1

        end = data.find(b"\x00", pos)
        if end == -1:
            break
        # The placeholder string — captured for completeness but rarely useful
        _placeholder = data[pos:end].decode("utf-8", errors="replace")
        pos = end + 1

        by_lang.setdefault(lang_id, []).append(primary)

    return by_lang


def parse_objd(data: bytes) -> dict:
    """Parse an OBJD resource — extract price and GUID.

    Verified empirically against Legacy Collection objects.package:
        0x00..0x3F: 64-byte filename
        0x40:       version (uint16) — observed 0x008B = 139
        0x5C:       object GUID (uint32) — repeated at 0x70
        0x64:       catalog price in Simoleons (uint32)

    Motive deltas, skill effects, and other fields exist in the body but their
    offsets vary by OBJD version; left for a future pass. We have motive data
    from FAQ sources for several packs already.
    """
    if len(data) < 0x70:
        return {"_truncated": True, "size": len(data)}

    guid  = struct.unpack_from("<I", data, 0x5C)[0]
    price = struct.unpack_from("<I", data, 0x64)[0]

    return {
        "price": price,
        "guid": guid,
    }


@dataclass
class TGI4:
    """A (type, group, instance_lo, instance_hi) reference to another resource."""
    type_id: int
    group_id: int
    instance_id: int
    instance_hi: int

    def key(self) -> tuple[int, int, int, int]:
        return (self.type_id, self.group_id, self.instance_id, self.instance_hi)


def parse_3idr(data: bytes) -> list[TGI4]:
    """Parse a 3IDR (ID Reference File) — list of TGI4 references to other resources.

    Layout per chieltbest/dbpf sim_outfits.rs:
        magic         u32 LE = 0xDEADBEEF
        version       u32 — 1 = legacy (4-byte instance), 2 = v7.2 (8-byte instance)
        count         u32
        count × Entry:
            type_id     u32
            group_id    u32
            instance_id u32
            instance_hi u32 (only if version >= 2)
    """
    if len(data) < 12 or data[:4] != b"\xEF\xBE\xAD\xDE":
        return []
    version = struct.unpack_from("<I", data, 4)[0]
    count = struct.unpack_from("<I", data, 8)[0]
    entries: list[TGI4] = []
    entry_size = 16 if version >= 2 else 12
    pos = 12
    for _ in range(count):
        if pos + entry_size > len(data):
            break
        tid = struct.unpack_from("<I", data, pos)[0]
        gid = struct.unpack_from("<I", data, pos + 4)[0]
        iid = struct.unpack_from("<I", data, pos + 8)[0]
        ihi = struct.unpack_from("<I", data, pos + 12)[0] if version >= 2 else 0
        entries.append(TGI4(tid, gid, iid, ihi))
        pos += entry_size
    return entries


# Binary CPF type codes (per chieltbest/dbpf cpf module; uses Sims 2's "AnyXxx" tagged types)
_CPF_TYPE_NAMES = {
    0xEB61E4F7: "uint",
    0x0B8BEA18: "string",
    0xCBA908E1: "dword",
    0xABC78708: "float",
    0x0C264712: "bool",
    0x2CB1AC91: "float",
    0xCD4FE9A1: "int",
}


def parse_cpf(data: bytes) -> dict[str, object]:
    """Parse a CPF (Catalog Property File) — used by GZPS / TPRP and friends.

    Sims 2 ships CPFs in two equivalent forms: binary (magic 0xCBE750E0) and XML
    (`<?xml ... <cGZPropertySetString>`). Both encode the same key/value list.

    Returns a flat dict {property_name: value}. XML payloads are parsed into the
    same shape; numeric strings stay as strings (matching their XML type).
    """
    if len(data) < 6:
        return {}

    if data[:4] == b"\xE0\x50\xE7\xCB":
        # Binary CPF
        pos = 4
        _version = struct.unpack_from("<H", data, pos)[0]; pos += 2
        count = struct.unpack_from("<I", data, pos)[0]; pos += 4
        out: dict[str, object] = {}
        for _ in range(count):
            if pos + 8 > len(data):
                break
            type_code = struct.unpack_from("<I", data, pos)[0]; pos += 4
            name_len = struct.unpack_from("<I", data, pos)[0]; pos += 4
            if pos + name_len > len(data):
                break
            name = data[pos:pos + name_len].decode("latin1", errors="replace")
            pos += name_len
            kind = _CPF_TYPE_NAMES.get(type_code)
            if kind == "string":
                if pos + 4 > len(data):
                    break
                slen = struct.unpack_from("<I", data, pos)[0]; pos += 4
                out[name] = data[pos:pos + slen].decode("latin1", errors="replace")
                pos += slen
            elif kind == "bool":
                out[name] = bool(data[pos]); pos += 1
            elif kind == "float":
                out[name] = struct.unpack_from("<f", data, pos)[0]; pos += 4
            else:  # uint / dword / int / unknown → treat as u32
                out[name] = struct.unpack_from("<I", data, pos)[0]; pos += 4
        return out

    if data[:5] == b"<?xml":
        # XML CPF — use stdlib ElementTree
        import xml.etree.ElementTree as ET
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            return {}
        out = {}
        for child in root:
            name = child.attrib.get("key", "")
            text = (child.text or "").strip()
            tag = child.tag
            if tag == "AnyUint32" or tag == "AnyInt32":
                out[name] = int(text) if text else 0
            elif tag == "AnyFloat32":
                out[name] = float(text) if text else 0.0
            elif tag == "AnyBoolean":
                out[name] = text.lower() in ("1", "true")
            else:
                out[name] = text
        return out

    return {}


def parse_txmt_properties(data: bytes) -> dict[str, str]:
    """Parse a TXMT (Material Definition) — return its (name → value) dict.

    The texture reference lives at the property `stdMatBaseTextureName`; the
    value is the matching TXTR's cSGResource name minus its `_txtr` suffix.
    """
    pos = 0
    if len(data) >= 4 and data[:4] == b"\x01\x00\xff\xff":
        pos = 4
    if pos + 4 > len(data):
        return {}
    link_count = _read_u32(data, pos); pos += 4
    pos += link_count * 16
    if pos + 4 > len(data):
        return {}
    item_count = _read_u32(data, pos); pos += 4
    pos += item_count * 4

    _entry_name, pos = _read_big_string(data, pos)
    if pos + 8 > len(data):
        return {}
    _entry_type = _read_u32(data, pos); pos += 4
    _version = _read_u32(data, pos); pos += 4
    sg, pos = _read_big_string(data, pos)
    if sg != "cSGResource":
        return {}
    pos += 8
    _name, pos = _read_big_string(data, pos)
    _desc, pos = _read_big_string(data, pos)
    _mat_type, pos = _read_big_string(data, pos)
    if pos + 4 > len(data):
        return {}
    prop_count = _read_u32(data, pos); pos += 4
    props: dict[str, str] = {}
    for _ in range(prop_count):
        name, pos = _read_big_string(data, pos)
        value, pos = _read_big_string(data, pos)
        props[name] = value
    return props


# ---------------------------------------------------------------------------
# TXTR (Texture Resource) — bitmap, possibly DXT-compressed.
# ---------------------------------------------------------------------------

TXTR_FMT_RAW_ARGB32 = 1   # 4 bytes per pixel (B, G, R, A in stored order)
TXTR_FMT_RAW_RGB24  = 2   # 3 bytes per pixel (B, G, R)
TXTR_FMT_ALPHA      = 3   # 1 byte per pixel (alpha only)
TXTR_FMT_DXT1       = 4   # BC1 (4 bits/pixel)
TXTR_FMT_DXT3       = 5   # BC2 (8 bits/pixel)
TXTR_FMT_GRAYSCALE  = 6
TXTR_FMT_ALT_ARGB32 = 7
TXTR_FMT_DXT5       = 8   # BC3 (8 bits/pixel)
TXTR_FMT_ALT_RGB24  = 9


@dataclass
class TXTR:
    name: str
    # Full TXTR dimensions (largest mip). May exceed what we actually extracted
    # if the largest mip(s) are stored as LIFO references.
    width: int
    height: int
    format: int      # one of TXTR_FMT_*
    purpose: float   # 1.0=Object, 2.0=Outfit, 3.0=Interface
    # Dimensions of the largest EMBEDDED mip — what `largest_mip_data` contains.
    # Equals (width, height) if all mips were embedded; smaller otherwise.
    extracted_width: int
    extracted_height: int
    largest_mip_data: bytes


def _decode_dxt_color_block(c0: int, c1: int, indices: int, has_alpha_in_color: bool) -> list[tuple[int, int, int, int]]:
    """Decode an 8-byte DXT1-style color block into 16 RGBA pixels.

    has_alpha_in_color=True means the third palette entry is averaged and
    the fourth is transparent black (DXT1 mode). False means both
    interpolations are weighted averages (DXT3/DXT5 — alpha comes from a
    separate block).
    """
    def rgb565(c: int) -> tuple[int, int, int]:
        r = (c >> 11) & 0x1F
        g = (c >> 5) & 0x3F
        b = c & 0x1F
        return ((r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2))

    r0, g0, b0 = rgb565(c0)
    r1, g1, b1 = rgb565(c1)
    palette: list[tuple[int, int, int, int]]
    if c0 > c1 or not has_alpha_in_color:
        palette = [
            (r0, g0, b0, 255),
            (r1, g1, b1, 255),
            ((2 * r0 + r1) // 3, (2 * g0 + g1) // 3, (2 * b0 + b1) // 3, 255),
            ((r0 + 2 * r1) // 3, (g0 + 2 * g1) // 3, (b0 + 2 * b1) // 3, 255),
        ]
    else:
        # DXT1 with 1-bit alpha: third entry is average, fourth is transparent
        palette = [
            (r0, g0, b0, 255),
            (r1, g1, b1, 255),
            ((r0 + r1) // 2, (g0 + g1) // 2, (b0 + b1) // 2, 255),
            (0, 0, 0, 0),
        ]
    return [palette[(indices >> (i * 2)) & 0x3] for i in range(16)]


def decode_dxt(data: bytes, width: int, height: int, fmt: int) -> bytes:
    """Decode a DXT1/DXT3/DXT5 compressed texture to RGBA8 row-major bytes.

    DXT block size:
        DXT1 (BC1): 8 bytes per 4x4 block
        DXT3 (BC2): 16 bytes per 4x4 block — explicit 4-bit alpha
        DXT5 (BC3): 16 bytes per 4x4 block — interpolated 8-bit alpha
    """
    blocks_x = (width + 3) // 4
    blocks_y = (height + 3) // 4
    out = bytearray(width * height * 4)
    block_size = 8 if fmt == TXTR_FMT_DXT1 else 16
    pos = 0
    for by in range(blocks_y):
        for bx in range(blocks_x):
            block = data[pos:pos + block_size]
            pos += block_size

            if fmt == TXTR_FMT_DXT1:
                c0 = struct.unpack_from("<H", block, 0)[0]
                c1 = struct.unpack_from("<H", block, 2)[0]
                indices = struct.unpack_from("<I", block, 4)[0]
                pixels = _decode_dxt_color_block(c0, c1, indices, has_alpha_in_color=True)
                alphas = [p[3] for p in pixels]
                rgbs = [p[:3] for p in pixels]
            else:
                # DXT3 + DXT5 share the same color block layout in the last 8 bytes
                c0 = struct.unpack_from("<H", block, 8)[0]
                c1 = struct.unpack_from("<H", block, 10)[0]
                indices = struct.unpack_from("<I", block, 12)[0]
                pixels = _decode_dxt_color_block(c0, c1, indices, has_alpha_in_color=False)
                rgbs = [p[:3] for p in pixels]

                if fmt == TXTR_FMT_DXT3:
                    # 64 bits of 4-bit alpha per pixel
                    alphas = []
                    for i in range(8):
                        a0 = block[i] & 0x0F
                        a1 = (block[i] >> 4) & 0x0F
                        # Expand 4-bit to 8-bit by replicating high nibble
                        alphas.append((a0 << 4) | a0)
                        alphas.append((a1 << 4) | a1)
                else:
                    # DXT5: alpha block = 2 endpoints + interpolated palette
                    a0 = block[0]
                    a1 = block[1]
                    if a0 > a1:
                        a_palette = [
                            a0, a1,
                            (6 * a0 + 1 * a1) // 7,
                            (5 * a0 + 2 * a1) // 7,
                            (4 * a0 + 3 * a1) // 7,
                            (3 * a0 + 4 * a1) // 7,
                            (2 * a0 + 5 * a1) // 7,
                            (1 * a0 + 6 * a1) // 7,
                        ]
                    else:
                        a_palette = [
                            a0, a1,
                            (4 * a0 + 1 * a1) // 5,
                            (3 * a0 + 2 * a1) // 5,
                            (2 * a0 + 3 * a1) // 5,
                            (1 * a0 + 4 * a1) // 5,
                            0, 255,
                        ]
                    a_indices_lo = (block[2] | (block[3] << 8) | (block[4] << 16))
                    a_indices_hi = (block[5] | (block[6] << 8) | (block[7] << 16))
                    a_indices = a_indices_lo | (a_indices_hi << 24)
                    alphas = [a_palette[(a_indices >> (i * 3)) & 0x7] for i in range(16)]

            # Write into output
            for py in range(4):
                for px in range(4):
                    pi = py * 4 + px
                    ox = bx * 4 + px
                    oy = by * 4 + py
                    if ox < width and oy < height:
                        oi = (oy * width + ox) * 4
                        r, g, b = rgbs[pi]
                        out[oi]     = r
                        out[oi + 1] = g
                        out[oi + 2] = b
                        out[oi + 3] = alphas[pi]
    return bytes(out)


def parse_txtr(data: bytes) -> TXTR | None:
    """Parse a TXTR (Texture Resource) and return its largest mipmap.

    Structure per chieltbest/dbpf texture_resource/mod.rs:
        (DBPF resource wrapper)
        FileName (cSGResource block)
        width: u32, height: u32, format: u32, mip_levels: u32
        purpose: f32 (Known: 1=Object, 2=Outfit, 3=Interface; or arbitrary)
        num_textures: u32, unknown: u32
        if version == V9: file_name_repeat: BigString
        for each texture:
            if version == V9: mip_levels: u32
            for each mip level:
                magic byte (0=Embedded, 1=LIFOFile)
                if Embedded: num_input_bytes u32 + bytes
                if LIFOFile: file_name BigString
            creator_id: u32
            if version == V9: FormatFlag (f32 = 10.0)

    Returns None on parse failure or if the largest mip is a LIFO reference
    (we don't follow LIFO files for v1).
    """
    pos = 0
    if len(data) >= 4 and data[:4] == b"\x01\x00\xff\xff":
        pos = 4
    if pos + 4 > len(data):
        return None
    link_count = _read_u32(data, pos); pos += 4
    pos += link_count * 16
    if pos + 4 > len(data):
        return None
    item_count = _read_u32(data, pos); pos += 4
    pos += item_count * 4  # skip type index

    _entry_name, pos = _read_big_string(data, pos)
    if pos + 8 > len(data):
        return None
    _entry_type = _read_u32(data, pos); pos += 4
    version = _read_u32(data, pos); pos += 4

    sg_marker, pos = _read_big_string(data, pos)
    if sg_marker != "cSGResource":
        return None
    pos += 8
    txtr_name, pos = _read_big_string(data, pos)

    if pos + 24 > len(data):
        return None
    width = _read_u32(data, pos); pos += 4
    height = _read_u32(data, pos); pos += 4
    fmt = _read_u32(data, pos); pos += 4
    mip_levels = _read_u32(data, pos); pos += 4
    purpose = struct.unpack_from("<f", data, pos)[0]; pos += 4
    num_textures = _read_u32(data, pos); pos += 4
    _unknown = _read_u32(data, pos); pos += 4

    if version == 9:
        # file_name_repeat
        _name2, pos = _read_big_string(data, pos)

    # Walk to the first texture's largest mipmap (highest index = largest in DDS)
    if num_textures < 1:
        return None
    if version == 9:
        if pos + 4 > len(data):
            return None
        per_tex_mips = _read_u32(data, pos); pos += 4
    else:
        per_tex_mips = mip_levels

    # Mipmaps are stored smallest first, largest last. Some TXTRs store the
    # one or two largest mips as LIFO references (external files); we don't
    # follow those for v1, so settle for the largest *embedded* mip.
    largest_data: bytes | None = None
    largest_mip_shift = -1  # 0 = full size; per_tex_mips - 1 = smallest
    for i in range(per_tex_mips):
        if pos + 1 > len(data):
            return None
        magic = data[pos]; pos += 1
        # Sims 2 stores mip index 0 = smallest, so the "shift from full size"
        # is (per_tex_mips - 1) - i. Lower shift = larger image.
        mip_shift = (per_tex_mips - 1) - i
        if magic == 0:
            if pos + 4 > len(data):
                return None
            n = _read_u32(data, pos); pos += 4
            if pos + n > len(data):
                return None
            largest_data = data[pos:pos + n]
            largest_mip_shift = mip_shift
            pos += n
        elif magic == 1:
            _lifo_name, pos = _read_big_string(data, pos)
            # Skip; do not update largest_data
        else:
            return None
    if largest_data is None:
        return None

    extracted_w = max(width >> largest_mip_shift, 1)
    extracted_h = max(height >> largest_mip_shift, 1)

    return TXTR(
        name=txtr_name,
        width=width,
        height=height,
        format=fmt,
        purpose=purpose,
        extracted_width=extracted_w,
        extracted_height=extracted_h,
        largest_mip_data=largest_data,
    )


# ---------------------------------------------------------------------------
# GMDC (Geometric Data Container) — mesh: vertices, normals, UVs, faces.
# Structure cross-checked against chieltbest/dbpf's
# resource_collection/geometric_data_container/mod.rs (GPL-3, used as spec only).
# ---------------------------------------------------------------------------

# AttributeType values (from chieltbest's AttributeType enum)
GMDC_ATTR_POSITIONS  = 0x5B830781  # F32Vec3
GMDC_ATTR_NORMALS    = 0x3B83078B  # F32Vec3
GMDC_ATTR_TEXCOORDS  = 0xBB8307AB  # F32Vec2
GMDC_ATTR_TANGENTS   = 0x89D92BA0
GMDC_ATTR_BONE_KEYS  = 0xFBD70111
GMDC_ATTR_BONE_WEIGHTS = 0x3BD70105

# BlockFormat enum
GMDC_FMT_F32_SCALAR = 0
GMDC_FMT_F32_VEC2   = 1
GMDC_FMT_F32_VEC3   = 2
GMDC_FMT_U8_VEC4    = 4

# IndexSet enum
GMDC_IDX_MAIN  = 0  # use vertex_indices from AttributeGroup
GMDC_IDX_NORMS = 1  # use normal_indices
GMDC_IDX_UV    = 2  # use uv_indices
GMDC_IDX_NONE  = 3  # data is already in the correct order, no remapping


@dataclass
class GMDCAttributeBuffer:
    binding_type: int
    binding_slot: int
    block_format: int
    index_set: int
    data: bytes
    references: list[int]

    @property
    def num_components(self) -> int:
        return {0: 1, 1: 2, 2: 3, 4: 4}.get(self.block_format, 0)

    @property
    def component_size(self) -> int:
        return 4 if self.block_format <= 2 else 1

    @property
    def element_size(self) -> int:
        return self.num_components * self.component_size


@dataclass
class GMDCAttributeGroup:
    attributes: list[int]      # indices into GMDC.attribute_buffers
    number_elements: int
    vertex_indices: list[int]
    normal_indices: list[int]
    uv_indices: list[int]


@dataclass
class GMDCMesh:
    primitive_type: int  # 0=Points, 1=Lines, 2=Triangles
    attribute_group_index: int
    name: str
    indices: list[int]
    bone_references: list[int]


@dataclass
class GMDC:
    name: str
    version: int  # ResourceBlockVersion — controls Reference width (u16 vs u32)
    attribute_buffers: list[GMDCAttributeBuffer]
    attribute_groups: list[GMDCAttributeGroup]
    meshes: list[GMDCMesh]


def _read_u8(b: bytes, p: int) -> int:
    return b[p]


def _read_u16(b: bytes, p: int) -> int:
    return struct.unpack_from("<H", b, p)[0]


def _read_u32(b: bytes, p: int) -> int:
    return struct.unpack_from("<I", b, p)[0]


def _read_i32(b: bytes, p: int) -> int:
    return struct.unpack_from("<i", b, p)[0]


def _read_big_string(b: bytes, p: int) -> tuple[str, int]:
    """Read a Sims 2 BigString: 7-bit-encoded length + UTF-8 bytes.

    The length is a varint where the high bit indicates continuation. Sims 2
    catalog/scenegraph names are all <128 chars so the single-byte form covers
    every observed case in practice.
    """
    if p >= len(b):
        return "", p
    length = b[p]
    p += 1
    if length & 0x80:
        # Multi-byte varint: continue reading low 7 bits until high bit cleared.
        length &= 0x7F
        shift = 7
        while p < len(b):
            byte = b[p]
            p += 1
            length |= (byte & 0x7F) << shift
            shift += 7
            if not (byte & 0x80):
                break
    s = b[p:p + length].decode("latin1", errors="replace")
    return s, p + length


def _read_reference(b: bytes, p: int, version: int) -> tuple[int, int]:
    if version >= 4:
        return _read_u16(b, p), p + 2
    return _read_u32(b, p), p + 4


def parse_gmdc(data: bytes) -> GMDC | None:
    """Parse a GMDC (Geometric Data Container) standalone resource.

    Returns None if the resource isn't a valid GMDC. Skips bones,
    blend_group_bindings, and bounding meshes — we don't need them for a
    T-pose viewer.
    """
    pos = 0

    # Optional ResourceVersion magic (0xFFFF0001 LE)
    if len(data) >= 4 and data[:4] == b"\x01\x00\xff\xff":
        pos = 4

    # FileLinks: link_count + count * (group, instance[, ihi], type_id)
    if pos + 4 > len(data):
        return None
    link_count = _read_u32(data, pos); pos += 4
    pos += link_count * 16  # v7.2 link entries are 16 bytes (skip)

    # item_count + index of types + entries
    if pos + 4 > len(data):
        return None
    item_count = _read_u32(data, pos); pos += 4
    if item_count != 1:
        return None  # we only handle single-entry GMDC resources for v1
    pos += item_count * 4  # skip type index

    # ResourceEntry: name BigString, type_id u32, version u32
    _entry_name, pos = _read_big_string(data, pos)
    if pos + 8 > len(data):
        return None
    _entry_type = _read_u32(data, pos); pos += 4
    version = _read_u32(data, pos); pos += 4

    # FileName: "cSGResource" BigString, block_id u32, version u32, name BigString
    sg_marker, pos = _read_big_string(data, pos)
    if sg_marker != "cSGResource":
        return None
    pos += 8  # block_id + version
    gmdc_name, pos = _read_big_string(data, pos)

    # AttributeBuffers
    if pos + 4 > len(data):
        return None
    buf_count = _read_u32(data, pos); pos += 4
    buffers: list[GMDCAttributeBuffer] = []
    for _ in range(buf_count):
        if pos + 20 > len(data):
            return None
        _num_elements = _read_u32(data, pos); pos += 4
        binding_type = _read_u32(data, pos); pos += 4
        binding_slot = _read_u32(data, pos); pos += 4
        block_format = _read_u32(data, pos); pos += 4
        index_set = _read_u32(data, pos); pos += 4
        data_size = _read_u32(data, pos); pos += 4
        buf_data = data[pos:pos + data_size]
        pos += data_size
        ref_count = _read_u32(data, pos); pos += 4
        refs: list[int] = []
        for _ in range(ref_count):
            r, pos = _read_reference(data, pos, version)
            refs.append(r)
        buffers.append(GMDCAttributeBuffer(
            binding_type=binding_type,
            binding_slot=binding_slot,
            block_format=block_format,
            index_set=index_set,
            data=buf_data,
            references=refs,
        ))

    # AttributeGroups
    if pos + 4 > len(data):
        return None
    group_count = _read_u32(data, pos); pos += 4
    groups: list[GMDCAttributeGroup] = []
    for _ in range(group_count):
        attr_count = _read_u32(data, pos); pos += 4
        attrs: list[int] = []
        for _ in range(attr_count):
            r, pos = _read_reference(data, pos, version)
            attrs.append(r)
        number_elements = _read_u32(data, pos); pos += 4
        _ref_active = _read_u32(data, pos); pos += 4

        v_count = _read_u32(data, pos); pos += 4
        v_idx: list[int] = []
        for _ in range(v_count):
            r, pos = _read_reference(data, pos, version)
            v_idx.append(r)
        n_count = _read_u32(data, pos); pos += 4
        n_idx: list[int] = []
        for _ in range(n_count):
            r, pos = _read_reference(data, pos, version)
            n_idx.append(r)
        u_count = _read_u32(data, pos); pos += 4
        u_idx: list[int] = []
        for _ in range(u_count):
            r, pos = _read_reference(data, pos, version)
            u_idx.append(r)
        groups.append(GMDCAttributeGroup(
            attributes=attrs,
            number_elements=number_elements,
            vertex_indices=v_idx,
            normal_indices=n_idx,
            uv_indices=u_idx,
        ))

    # Meshes
    if pos + 4 > len(data):
        return None
    mesh_count = _read_u32(data, pos); pos += 4
    meshes: list[GMDCMesh] = []
    for _ in range(mesh_count):
        primitive_type = _read_u32(data, pos); pos += 4
        attribute_group_index = _read_u32(data, pos); pos += 4
        mesh_name, pos = _read_big_string(data, pos)
        idx_count = _read_u32(data, pos); pos += 4
        indices: list[int] = []
        for _ in range(idx_count):
            r, pos = _read_reference(data, pos, version)
            indices.append(r)
        _opacity = _read_i32(data, pos); pos += 4
        bone_refs: list[int] = []
        if version > 1:
            br_count = _read_u32(data, pos); pos += 4
            for _ in range(br_count):
                r, pos = _read_reference(data, pos, version)
                bone_refs.append(r)
        meshes.append(GMDCMesh(
            primitive_type=primitive_type,
            attribute_group_index=attribute_group_index,
            name=mesh_name,
            indices=indices,
            bone_references=bone_refs,
        ))

    # Skip bones, blend_group_bindings, bounding_mesh, dynamic_bounding_mesh.

    return GMDC(
        name=gmdc_name,
        version=version,
        attribute_buffers=buffers,
        attribute_groups=groups,
        meshes=meshes,
    )


def parse_filelinks(data: bytes) -> list[TGI4]:
    """Parse a scenegraph resource's FileLinks header (CRES/SHPE/GMND/GMDC/...).

    Per chieltbest/dbpf resource_collection/mod.rs `ResourceCollection`:
        optional u32 magic 0xFFFF0001 → if present, `version` flag = true
        u32 link_count
        link_count × FileLink (12 or 16 bytes depending on version)

    FileLink (version=true): u32 group_id, u32 instance_id, u32 resource_id, u32 type_id
    FileLink (version=false): u32 group_id, u32 instance_id, u32 type_id

    Returns the parsed TGI4 references (other resources this one links to). May
    return an empty list if the resource uses embedded-name references instead.
    """
    if len(data) < 8:
        return []
    pos = 0
    has_version = data[:4] == b"\x01\x00\xff\xff"
    if has_version:
        pos = 4
    if pos + 4 > len(data):
        return []
    link_count = struct.unpack_from("<I", data, pos)[0]
    pos += 4
    entry_size = 16 if has_version else 12
    if pos + entry_size * link_count > len(data):
        return []
    out: list[TGI4] = []
    for _ in range(link_count):
        gid = struct.unpack_from("<I", data, pos)[0]
        iid = struct.unpack_from("<I", data, pos + 4)[0]
        if has_version:
            ihi = struct.unpack_from("<I", data, pos + 8)[0]
            tid = struct.unpack_from("<I", data, pos + 12)[0]
        else:
            ihi = 0
            tid = struct.unpack_from("<I", data, pos + 8)[0]
        out.append(TGI4(tid, gid, iid, ihi))
        pos += entry_size
    return out


def extract_scenegraph_name(data: bytes) -> str | None:
    """Extract the cSGResource name from a scenegraph resource (CRES/SHPE/GMND/GMDC/TXMT/TXTR).

    Scenegraph resources embed a `cSGResource` block whose payload is
    (block_id u32, version u32, name BigString). The name is the resource's
    self-identifier — what other scenegraph resources reference it by.
    """
    marker = b"\x0bcSGResource"  # 0x0B = length prefix for "cSGResource" (11 chars)
    idx = data.find(marker)
    if idx < 0:
        return None
    pos = idx + len(marker) + 8  # skip block_id + version (4 + 4)
    if pos >= len(data):
        return None
    length = data[pos]
    # BigString uses a 7-bit varint length; high bit set means continuation.
    # For Sims 2 names (always <128 chars) the single-byte form is sufficient.
    if length & 0x80:
        return None
    pos += 1
    if pos + length > len(data):
        return None
    return data[pos:pos + length].decode("latin1", errors="replace")


def extract_referenced_names(data: bytes, suffix: str) -> list[str]:
    """Find every length-prefixed ASCII string in a scenegraph resource that
    ends in the given suffix (e.g. "_gmnd", "_gmdc", "_txmt", "_txtr").

    Used to walk SHPE → GMND → GMDC by name. Sims 2 scene graphs reference
    other resources by their cSGResource name; the names follow a strict
    suffix convention so simple string scanning is reliable in practice.
    """
    out: list[str] = []
    suffix_bytes = suffix.encode("latin1")
    pos = 0
    while pos < len(data) - 1:
        length = data[pos]
        if 4 <= length <= 127 and pos + 1 + length <= len(data):
            payload = data[pos + 1:pos + 1 + length]
            if payload.endswith(suffix_bytes) and all(32 <= b < 127 for b in payload):
                out.append(payload.decode("latin1"))
                pos += 1 + length
                continue
        pos += 1
    return out


def english_strings(ctss_parsed: dict[int, list[str]]) -> tuple[str | None, str | None]:
    """Return (name, description) for English from a parsed CTSS, or (None, None).

    Sims 2 uses 0x01=EN-US and 0x02=EN-UK. EN-US is the canonical English source
    in Legacy Collection. Falls back to EN-UK if EN-US is missing.
    """
    for lang in (ENGLISH_LANG_ID, 0x02):
        strs = ctss_parsed.get(lang) or []
        if strs:
            name = strs[0].strip() if len(strs) >= 1 else None
            desc = strs[1].strip() if len(strs) >= 2 else None
            return (name or None, desc or None)
    return (None, None)


def extract_catalog(pkg: Package) -> list[dict]:
    """Walk a Package, return list of catalog entries keyed by group_id.

    Pairs CTSS (descriptions) with OBJD (price/motives) by group_id, and counts
    MMAT/GZPS resources in the same group to derive num_colours.
    """
    # Index resources by group
    by_group: dict[int, dict] = {}
    for r in pkg.resources:
        g = by_group.setdefault(r.group_id, {"objds": [], "ctsses": [], "mmats": 0, "gzpses": 0})
        if r.type_id == TYPE_OBJD:
            g["objds"].append(r)
        elif r.type_id == TYPE_CTSS:
            g["ctsses"].append(r)
        elif r.type_id == TYPE_MMAT:
            g["mmats"] += 1
        elif r.type_id == TYPE_GZPS:
            g["gzpses"] += 1

    entries: list[dict] = []
    for group_id, group in by_group.items():
        if not group["ctsses"] and not group["objds"]:
            continue
        # Take first CTSS / OBJD per group (most common case)
        ctss_r = group["ctsses"][0] if group["ctsses"] else None
        objd_r = group["objds"][0] if group["objds"] else None

        name = description = None
        if ctss_r:
            try:
                parsed = parse_ctss(ctss_r.data())
                name, description = english_strings(parsed)
            except Exception as e:
                name = f"[CTSS parse error: {e}]"

        objd_info: dict = {}
        if objd_r:
            try:
                objd_info = parse_objd(objd_r.data())
            except Exception as e:
                objd_info = {"_error": str(e)}

        entries.append({
            "group_id": group_id,
            "guid": objd_info.get("guid"),
            "name": name,
            "description": description,
            "price": objd_info.get("price"),
            "motives": objd_info.get("motives") or None,
            "num_colours": group["mmats"] or group["gzpses"] or None,
        })

    return entries


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(f"Usage: {argv[0]} <package_file_or_dir> [--json]", file=sys.stderr)
        print("       Walks a .package or a directory of .package files,", file=sys.stderr)
        print("       extracts CTSS/OBJD/MMAT catalog data, prints JSON.", file=sys.stderr)
        return 2

    target = Path(argv[1])
    as_json = "--json" in argv[2:]

    paths: list[Path] = []
    if target.is_dir():
        paths = sorted(target.rglob("*.package"))
    elif target.is_file():
        paths = [target]
    else:
        print(f"Not a file or directory: {target}", file=sys.stderr)
        return 1

    all_entries: list[dict] = []
    for p in paths:
        try:
            pkg = read_package(p)
        except Exception as e:
            print(f"[skip] {p}: {e}", file=sys.stderr)
            continue
        entries = extract_catalog(pkg)
        for e in entries:
            e["_package"] = str(p)
        all_entries.extend(entries)
        print(f"{p.name}: {pkg.header['index_count']} resources, {len(entries)} catalog entries", file=sys.stderr)

    if as_json:
        print(json.dumps(all_entries, indent=2, ensure_ascii=False))
    else:
        # Pretty summary: show entries that have a name
        for e in all_entries:
            if e.get("name"):
                print(f"  GUID {e['guid']!s:>10}  §{e['price']!s:>5}  {e['name'][:50]:<50}  | {(e['description'] or '')[:80]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
