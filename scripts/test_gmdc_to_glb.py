"""Build a complete textured GLB for outfit 0x0DCC7C4D — GMDC mesh + TXTR diffuse."""

from __future__ import annotations
import io
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from pygltflib import (
    GLTF2, Buffer, BufferView, Accessor, Mesh, Primitive, Attributes, Node, Scene,
    Asset, Image as GltfImage, Texture, Sampler, Material, PbrMetallicRoughness, TextureInfo,
)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import (  # noqa: E402
    read_package,
    parse_gmdc,
    parse_txtr,
    decode_dxt,
    GMDC_ATTR_POSITIONS,
    GMDC_ATTR_NORMALS,
    GMDC_ATTR_TEXCOORDS,
    GMDC_FMT_F32_VEC3,
    GMDC_FMT_F32_VEC2,
    TYPE_GMDC,
    TYPE_TXTR,
    TXTR_FMT_DXT1, TXTR_FMT_DXT3, TXTR_FMT_DXT5,
)

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"

# GMDC target — the high-quality LOD the GMND points to
GMDC_PKG = GAME / "Base/TSData/Res/Sims3D/Sims03.package"
GMDC_KEY = (TYPE_GMDC, 0x1C0532FA, 0xFF3B140A, 0x6088481F)

# TXTR target — afbodyslicksuit-red_txtr
TXTR_PKG = GAME / "Base/TSData/Res/Sims3D/Sims07.package"
TXTR_KEY = (TYPE_TXTR, 0x1C0532FA, 0xFFE823DD, 0x9495DE18)


def get_resource(pkg_path, key):
    pkg = read_package(pkg_path)
    for r in pkg.resources:
        if (r.type_id, r.group_id, r.instance_id, r.instance_hi) == key:
            return r
    return None


# ---- Load mesh ----
r = get_resource(GMDC_PKG, GMDC_KEY)
gmdc = parse_gmdc(r.data())
mesh_data = gmdc.meshes[0]
group = gmdc.attribute_groups[mesh_data.attribute_group_index]


def find_buf(binding_type, fmt):
    for idx in group.attributes:
        buf = gmdc.attribute_buffers[idx]
        if buf.binding_type == binding_type and buf.block_format == fmt and buf.data:
            return buf
    return None


positions_buf = find_buf(GMDC_ATTR_POSITIONS, GMDC_FMT_F32_VEC3)
normals_buf = find_buf(GMDC_ATTR_NORMALS, GMDC_FMT_F32_VEC3)
texcoords_buf = find_buf(GMDC_ATTR_TEXCOORDS, GMDC_FMT_F32_VEC2)

pos_bytes = positions_buf.data
nrm_bytes = normals_buf.data
uv_bytes = texcoords_buf.data
idx_bytes = struct.pack(f"<{len(mesh_data.indices)}H", *mesh_data.indices)

# Flip V coordinate — Sims 2 uses DirectX convention (V=0 at top); glTF uses
# OpenGL (V=0 at bottom). Without this the texture lands upside down.
uv_arr = np.frombuffer(uv_bytes, dtype=np.float32).reshape(-1, 2).copy()
uv_arr[:, 1] = 1.0 - uv_arr[:, 1]
uv_bytes = uv_arr.tobytes()

pos_arr = np.frombuffer(pos_bytes, dtype=np.float32).reshape(-1, 3)
pos_min = pos_arr.min(axis=0).tolist()
pos_max = pos_arr.max(axis=0).tolist()

# ---- Load + decode texture ----
r = get_resource(TXTR_PKG, TXTR_KEY)
txtr = parse_txtr(r.data())
assert txtr.format in (TXTR_FMT_DXT1, TXTR_FMT_DXT3, TXTR_FMT_DXT5)
rgba = decode_dxt(txtr.largest_mip_data, txtr.extracted_width, txtr.extracted_height, txtr.format)
img = Image.frombytes("RGBA", (txtr.extracted_width, txtr.extracted_height), rgba)
png_buf = io.BytesIO()
img.save(png_buf, format="PNG")
png_bytes = png_buf.getvalue()
print(f"Embedded PNG: {len(png_bytes)} bytes ({txtr.extracted_width}x{txtr.extracted_height})")


# ---- Build GLB ----
def pad4(b: bytes) -> bytes:
    return b + b"\x00" * ((4 - len(b) % 4) % 4)


big_buffer = b""
offsets = {}
for name, blob in (
    ("positions", pos_bytes),
    ("normals", nrm_bytes),
    ("texcoords", uv_bytes),
    ("indices", idx_bytes),
    ("texture", png_bytes),
):
    offsets[name] = (len(big_buffer), len(blob))
    big_buffer = pad4(big_buffer + blob)

gltf = GLTF2(
    asset=Asset(version="2.0", generator="sims2-toolkit"),
    buffers=[Buffer(byteLength=len(big_buffer))],
    bufferViews=[
        BufferView(buffer=0, byteOffset=offsets["positions"][0], byteLength=offsets["positions"][1], target=34962),
        BufferView(buffer=0, byteOffset=offsets["normals"][0], byteLength=offsets["normals"][1], target=34962),
        BufferView(buffer=0, byteOffset=offsets["texcoords"][0], byteLength=offsets["texcoords"][1], target=34962),
        BufferView(buffer=0, byteOffset=offsets["indices"][0], byteLength=offsets["indices"][1], target=34963),
        BufferView(buffer=0, byteOffset=offsets["texture"][0], byteLength=offsets["texture"][1]),
    ],
    accessors=[
        Accessor(bufferView=0, componentType=5126, count=len(pos_arr), type="VEC3", min=pos_min, max=pos_max),
        Accessor(bufferView=1, componentType=5126, count=len(nrm_bytes) // 12, type="VEC3"),
        Accessor(bufferView=2, componentType=5126, count=len(uv_bytes) // 8, type="VEC2"),
        Accessor(bufferView=3, componentType=5123, count=len(mesh_data.indices), type="SCALAR"),
    ],
    images=[GltfImage(bufferView=4, mimeType="image/png")],
    samplers=[Sampler(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)],
    textures=[Texture(sampler=0, source=0)],
    materials=[Material(
        pbrMetallicRoughness=PbrMetallicRoughness(
            baseColorTexture=TextureInfo(index=0),
            metallicFactor=0.0,
            roughnessFactor=0.8,
        ),
        alphaMode="MASK",
        alphaCutoff=0.5,
        doubleSided=True,
    )],
    meshes=[Mesh(primitives=[Primitive(
        attributes=Attributes(POSITION=0, NORMAL=1, TEXCOORD_0=2),
        indices=3,
        material=0,
        mode=4,
    )])],
    # Sims 2 (Z-up) → glTF (Y-up): 180° rotation around the Y+Z diagonal axis,
    # matching chieltbest/dbpf's gltf.rs convention.
    nodes=[Node(mesh=0, rotation=[0.0, 0.7071068, 0.7071068, 0.0])],
    scenes=[Scene(nodes=[0])],
    scene=0,
)

gltf.set_binary_blob(big_buffer)

out = Path(__file__).resolve().parent.parent / "data" / "outfits" / "0x0DCC7C4D.glb"
gltf.save_binary(str(out))
print(f"Written {out.relative_to(out.parent.parent)} ({out.stat().st_size} bytes)")
