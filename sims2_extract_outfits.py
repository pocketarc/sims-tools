"""Extract Sims 2 career outfit GUIDs as textured glTF/GLB files.

Reads the outfit-GUID list from `apps/careers/public/sims2/guid-options.json`
and walks the Sims 2 resource chain for each one:

    OBJD (by GUID, 0x0DCC7C4D-style)
      → 3IDR (sibling in OBJD's group, picks variant 1 by default)
        → GZPS (body part, in Skins.package's group)
          → 3IDR (sibling of the GZPS in its own group)
            → CRES + SHPE + TXMT (in the Sims3D group)
              → SHPE references GMND by name (cSGResource lookup)
                → GMND FileLinks to GMDC
              → TXMT property "stdMatBaseTextureName" → TXTR by name
                  (TXTR cSGResource name = <prop value> + "_txtr")

Outputs:
    data/outfits/0x<GUID>.glb
    data/outfits/0x<GUID>.json   (small manifest with chain trace)

Failures are logged and recorded in the manifest; the runner does not stop on
single-outfit errors so a partial batch still produces useful output.
"""

from __future__ import annotations
import argparse
import io
import json
import struct
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from pygltflib import (
    GLTF2, Buffer, BufferView, Accessor, Mesh, Primitive, Attributes, Node, Scene,
    Asset, Image as GltfImage, Texture, Sampler, Material, PbrMetallicRoughness, TextureInfo,
)

from sims2_dbpf import (
    parse_3idr,
    parse_cpf,
    parse_filelinks,
    parse_gmdc,
    parse_txtr,
    parse_txmt_properties,
    extract_referenced_names,
    decode_dxt,
    TYPE_3IDR,
    TYPE_GZPS,
    TYPE_SHPE,
    TYPE_GMND,
    TYPE_GMDC,
    TYPE_TXMT,
    TYPE_TXTR,
    GMDC_ATTR_POSITIONS,
    GMDC_ATTR_NORMALS,
    GMDC_ATTR_TEXCOORDS,
    GMDC_FMT_F32_VEC3,
    GMDC_FMT_F32_VEC2,
    TXTR_FMT_DXT1,
    TXTR_FMT_DXT3,
    TXTR_FMT_DXT5,
    TXTR_FMT_RAW_ARGB32,
    TXTR_FMT_RAW_RGB24,
)
from sims2_index import PackageIndex, PackageCache, fetch_resource, fetch_by_name, build_or_load

# The OBJD-aux CPF type (XML <cGZPropertySetString>) sibling of an outfit OBJD.
# Holds per-variant body-part index pointers (`le0_0`, `lk0`, etc.).
TYPE_OUTFIT_CPF = 0xAC598EAC


class ResolveError(Exception):
    pass


@dataclass
class OutfitChain:
    """Diagnostic record of the resolution chain for one outfit GUID."""
    guid: int
    objd_package: str = ""
    objd_group: int = 0
    variant_3idr_instance: int = 0
    gzps_name: str = ""
    gzps_tgi: tuple[int, int, int, int] | None = None
    shpe_name: str = ""
    gmnd_name: str = ""
    gmdc_name: str = ""
    txmt_props: dict | None = None
    txtr_name: str = ""
    txtr_size: tuple[int, int] = (0, 0)
    triangle_count: int = 0


def resolve_outfit(idx: PackageIndex, cache: PackageCache, guid: int, chain: OutfitChain):
    """Walk the outfit chain. Returns (gmdc, txtr_or_None). Updates `chain` in place."""

    # 1. OBJD wrapper by GUID
    objd_loc = idx.objd_by_guid.get(guid)
    if not objd_loc:
        raise ResolveError(f"no OBJD with GUID 0x{guid:08X}")
    pkg_rel, group_id = objd_loc
    chain.objd_package = pkg_rel
    chain.objd_group = group_id

    # 2. 3IDR in OBJD's group. Outfit objects ship 4 variants (adult-M/F,
    #    elder-M/F) at instances 1-4. We pick variant 1 (typically adult-M).
    variant = 1
    three_idr_tgi = (TYPE_3IDR, group_id, variant, 0)
    three_idr_r = fetch_resource(idx, cache, three_idr_tgi)
    if three_idr_r is None:
        # Fall back to any 3IDR in the group.
        candidates = idx.by_group_type.get((group_id, TYPE_3IDR), [])
        if not candidates:
            raise ResolveError(f"no 3IDR in group 0x{group_id:08X}")
        three_idr_tgi = sorted(candidates)[0]
        variant = three_idr_tgi[2]
        three_idr_r = fetch_resource(idx, cache, three_idr_tgi)
    chain.variant_3idr_instance = variant

    entries = parse_3idr(three_idr_r.data())

    # 3. Find which 3IDR index holds the primary body part.
    #    The sibling CPF (type 0xAC598EAC, same group/instance) carries
    #    `le0_0` — the 3IDR slot of the first body-part GZPS.
    body_idx = None
    cpf_tgi = (TYPE_OUTFIT_CPF, group_id, variant, 0)
    cpf_r = fetch_resource(idx, cache, cpf_tgi)
    if cpf_r is not None:
        props = parse_cpf(cpf_r.data())
        if isinstance(props.get("le0_0"), int):
            body_idx = props["le0_0"]

    # Choose the GZPS entry. If `le0_0` points at one, prefer it; otherwise
    # use the first GZPS in the table.
    body_entry = None
    if body_idx is not None and 0 <= body_idx < len(entries) and entries[body_idx].type_id == TYPE_GZPS:
        body_entry = entries[body_idx]
    if body_entry is None:
        body_entry = next((e for e in entries if e.type_id == TYPE_GZPS), None)
    if body_entry is None:
        raise ResolveError(f"3IDR has no GZPS entry")
    chain.gzps_tgi = body_entry.key()

    # 4. Look up the GZPS, parse for its name.
    gzps_r = fetch_resource(idx, cache, body_entry.key())
    if gzps_r is None:
        raise ResolveError(f"GZPS {body_entry} not indexed")
    gzps_props = parse_cpf(gzps_r.data())
    chain.gzps_name = gzps_props.get("name", "")

    # 5. The GZPS's own 3IDR shares its group + instance.
    gzps_3idr_tgi = (TYPE_3IDR, body_entry.group_id, body_entry.instance_id, body_entry.instance_hi)
    gzps_3idr_r = fetch_resource(idx, cache, gzps_3idr_tgi)
    if gzps_3idr_r is None:
        # Try without instance_hi
        gzps_3idr_tgi = (TYPE_3IDR, body_entry.group_id, body_entry.instance_id, 0)
        gzps_3idr_r = fetch_resource(idx, cache, gzps_3idr_tgi)
    if gzps_3idr_r is None:
        raise ResolveError(f"GZPS {chain.gzps_name!r} has no sibling 3IDR")
    gzps_entries = parse_3idr(gzps_3idr_r.data())

    # 6. From the GZPS 3IDR, pick the first SHPE and first TXMT entry.
    shpe_entry = next((e for e in gzps_entries if e.type_id == TYPE_SHPE), None)
    txmt_entry = next((e for e in gzps_entries if e.type_id == TYPE_TXMT), None)
    if shpe_entry is None:
        raise ResolveError(f"GZPS {chain.gzps_name!r} 3IDR has no SHPE")

    # 7. SHPE → GMND by name.
    shpe_r = fetch_resource(idx, cache, shpe_entry.key())
    if shpe_r is None:
        raise ResolveError(f"SHPE {shpe_entry} not indexed")
    gmnd_refs = extract_referenced_names(shpe_r.data(), "_gmnd")
    if not gmnd_refs:
        raise ResolveError(f"SHPE references no _gmnd name")
    chain.shpe_name = chain.gzps_name + "_shpe"  # heuristic
    chain.gmnd_name = gmnd_refs[0]
    gmnd_r = fetch_by_name(idx, cache, chain.gmnd_name)
    if gmnd_r is None:
        raise ResolveError(f"GMND {chain.gmnd_name!r} not indexed")

    # 8. GMND → GMDC via FileLinks.
    gmnd_links = parse_filelinks(gmnd_r.data())
    gmdc_link = next((l for l in gmnd_links if l.type_id == TYPE_GMDC), None)
    if gmdc_link is None:
        raise ResolveError(f"GMND {chain.gmnd_name!r} has no GMDC FileLink")
    gmdc_r = fetch_resource(idx, cache, gmdc_link.key())
    if gmdc_r is None:
        raise ResolveError(f"GMDC {gmdc_link} not indexed")
    gmdc = parse_gmdc(gmdc_r.data())
    if gmdc is None:
        raise ResolveError("GMDC parse returned None")
    chain.gmdc_name = gmdc.name
    if gmdc.meshes:
        chain.triangle_count = len(gmdc.meshes[0].indices) // 3

    # 9. TXMT → TXTR (optional).
    txtr = None
    if txmt_entry is not None:
        txmt_r = fetch_resource(idx, cache, txmt_entry.key())
        if txmt_r is not None:
            props = parse_txmt_properties(txmt_r.data())
            chain.txmt_props = {
                k: v for k, v in props.items()
                if k in ("stdMatBaseTextureName", "stdMatAlphaBlendMode")
            }
            base_name = props.get("stdMatBaseTextureName", "")
            if base_name:
                # TXTR cSGResource names carry an `_txtr` suffix that the
                # TXMT reference drops.
                txtr_name = base_name + "_txtr"
                txtr_r = fetch_by_name(idx, cache, txtr_name)
                if txtr_r is not None:
                    txtr = parse_txtr(txtr_r.data())
                    if txtr is not None:
                        chain.txtr_name = txtr.name
                        chain.txtr_size = (txtr.extracted_width, txtr.extracted_height)

    return gmdc, txtr


def build_glb(gmdc, txtr, out_path: Path) -> int:
    """Write a textured glTF/GLB for the given mesh + texture. Returns file size."""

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

    if positions_buf is None:
        raise ResolveError("GMDC has no positions buffer")

    pos_bytes = positions_buf.data
    nrm_bytes = normals_buf.data if normals_buf else b""
    uv_bytes = texcoords_buf.data if texcoords_buf else b""

    # Sims 2 stores V with origin at the top (DirectX style); glTF expects
    # V=0 at the bottom. Flip vertically so textures map right-side up.
    if uv_bytes:
        uv_arr = np.frombuffer(uv_bytes, dtype=np.float32).reshape(-1, 2).copy()
        uv_arr[:, 1] = 1.0 - uv_arr[:, 1]
        uv_bytes = uv_arr.tobytes()

    idx_bytes = struct.pack(f"<{len(mesh_data.indices)}H", *mesh_data.indices)

    pos_arr = np.frombuffer(pos_bytes, dtype=np.float32).reshape(-1, 3)
    pos_min = pos_arr.min(axis=0).tolist()
    pos_max = pos_arr.max(axis=0).tolist()

    # Decode the texture (if any) and embed as PNG.
    png_bytes = b""
    if txtr is not None and txtr.format in (TXTR_FMT_DXT1, TXTR_FMT_DXT3, TXTR_FMT_DXT5):
        rgba = decode_dxt(txtr.largest_mip_data, txtr.extracted_width, txtr.extracted_height, txtr.format)
        img = Image.frombytes("RGBA", (txtr.extracted_width, txtr.extracted_height), rgba)
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        png_bytes = buf.getvalue()
    elif txtr is not None and txtr.format == TXTR_FMT_RAW_ARGB32:
        arr = bytearray(txtr.largest_mip_data)
        rgba = bytearray(len(arr))
        for i in range(0, len(arr), 4):
            rgba[i + 0] = arr[i + 2]
            rgba[i + 1] = arr[i + 1]
            rgba[i + 2] = arr[i + 0]
            rgba[i + 3] = arr[i + 3]
        img = Image.frombytes("RGBA", (txtr.extracted_width, txtr.extracted_height), bytes(rgba))
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        png_bytes = buf.getvalue()

    def pad4(b: bytes) -> bytes:
        return b + b"\x00" * ((4 - len(b) % 4) % 4)

    big = b""
    offsets: dict[str, tuple[int, int]] = {}
    for name, blob in (
        ("positions", pos_bytes),
        ("normals", nrm_bytes),
        ("texcoords", uv_bytes),
        ("indices", idx_bytes),
        ("texture", png_bytes),
    ):
        if not blob:
            continue
        offsets[name] = (len(big), len(blob))
        big = pad4(big + blob)

    # Build glTF sections, only adding bufferViews/accessors for present data.
    bufferViews = []
    accessors = []
    bv_map: dict[str, int] = {}
    acc_map: dict[str, int] = {}

    bv_map["positions"] = len(bufferViews)
    bufferViews.append(BufferView(buffer=0, byteOffset=offsets["positions"][0],
                                  byteLength=offsets["positions"][1], target=34962))
    acc_map["positions"] = len(accessors)
    accessors.append(Accessor(bufferView=bv_map["positions"], componentType=5126,
                              count=len(pos_arr), type="VEC3", min=pos_min, max=pos_max))

    if nrm_bytes:
        bv_map["normals"] = len(bufferViews)
        bufferViews.append(BufferView(buffer=0, byteOffset=offsets["normals"][0],
                                      byteLength=offsets["normals"][1], target=34962))
        acc_map["normals"] = len(accessors)
        accessors.append(Accessor(bufferView=bv_map["normals"], componentType=5126,
                                  count=len(nrm_bytes) // 12, type="VEC3"))

    if uv_bytes:
        bv_map["texcoords"] = len(bufferViews)
        bufferViews.append(BufferView(buffer=0, byteOffset=offsets["texcoords"][0],
                                      byteLength=offsets["texcoords"][1], target=34962))
        acc_map["texcoords"] = len(accessors)
        accessors.append(Accessor(bufferView=bv_map["texcoords"], componentType=5126,
                                  count=len(uv_bytes) // 8, type="VEC2"))

    bv_map["indices"] = len(bufferViews)
    bufferViews.append(BufferView(buffer=0, byteOffset=offsets["indices"][0],
                                  byteLength=offsets["indices"][1], target=34963))
    acc_map["indices"] = len(accessors)
    accessors.append(Accessor(bufferView=bv_map["indices"], componentType=5123,
                              count=len(mesh_data.indices), type="SCALAR"))

    images = []
    textures = []
    samplers = []
    materials = []
    material_idx = None
    if png_bytes:
        bv_map["texture"] = len(bufferViews)
        bufferViews.append(BufferView(buffer=0, byteOffset=offsets["texture"][0],
                                      byteLength=offsets["texture"][1]))
        images.append(GltfImage(bufferView=bv_map["texture"], mimeType="image/png"))
        samplers.append(Sampler(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497))
        textures.append(Texture(sampler=0, source=0))
        materials.append(Material(
            pbrMetallicRoughness=PbrMetallicRoughness(
                baseColorTexture=TextureInfo(index=0),
                metallicFactor=0.0,
                roughnessFactor=0.8,
            ),
            alphaMode="MASK",
            alphaCutoff=0.5,
            doubleSided=True,
        ))
        material_idx = 0
    else:
        materials.append(Material(
            pbrMetallicRoughness=PbrMetallicRoughness(
                baseColorFactor=[0.7, 0.7, 0.7, 1.0],
                metallicFactor=0.0,
                roughnessFactor=0.9,
            ),
            doubleSided=True,
        ))
        material_idx = 0

    attrs_kwargs = {"POSITION": acc_map["positions"]}
    if "normals" in acc_map:
        attrs_kwargs["NORMAL"] = acc_map["normals"]
    if "texcoords" in acc_map:
        attrs_kwargs["TEXCOORD_0"] = acc_map["texcoords"]

    gltf = GLTF2(
        asset=Asset(version="2.0", generator="sims2-toolkit"),
        buffers=[Buffer(byteLength=len(big))],
        bufferViews=bufferViews,
        accessors=accessors,
        images=images,
        samplers=samplers,
        textures=textures,
        materials=materials,
        meshes=[Mesh(primitives=[Primitive(
            attributes=Attributes(**attrs_kwargs),
            indices=acc_map["indices"],
            material=material_idx,
            mode=4,
        )])],
        # Sims 2 (Z-up) → glTF (Y-up) coordinate fix.
        nodes=[Node(mesh=0, rotation=[0.0, 0.7071068, 0.7071068, 0.0])],
        scenes=[Scene(nodes=[0])],
        scene=0,
    )
    gltf.set_binary_blob(big)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    gltf.save_binary(str(out_path))
    return out_path.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", default=str(Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"))
    ap.add_argument("--guids", default="apps/careers/public/sims2/guid-options.json",
                    help="Source JSON. Reads outfits[].value entries as hex GUIDs.")
    ap.add_argument("--out", default="data/outfits", help="Output directory for GLBs and manifest.")
    ap.add_argument("--index-cache", default="data/package_index.bin")
    ap.add_argument("--only", default=None,
                    help="Comma-separated subset of GUIDs to extract (e.g. 0x0DCC7C4D,0x6CC1394A).")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    game_root = Path(args.game)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(args.guids) as f:
        spec = json.load(f)
    outfits = spec.get("outfits", [])

    if args.only:
        wanted = {int(g.replace("0X", "0x"), 16) for g in args.only.split(",")}
        outfits = [o for o in outfits if int(o["value"].replace("0X", "0x"), 16) in wanted]
    if args.limit:
        outfits = outfits[:args.limit]

    print(f"Loading package index...", file=sys.stderr)
    idx = build_or_load(game_root, Path(args.index_cache))
    cache = PackageCache(game_root, max_size=32)
    print(f"Index ready: {len(idx.objd_by_guid):,} OBJDs, {len(idx.by_name):,} named SG resources",
          file=sys.stderr)

    manifest: dict[str, dict] = {}
    success = fail = 0
    start = time.time()

    for entry in outfits:
        guid_hex = entry["value"].replace("0X", "0x")
        guid = int(guid_hex, 16)
        label = entry.get("label", "")

        chain = OutfitChain(guid=guid)
        thumb_size = None
        try:
            gmdc, txtr = resolve_outfit(idx, cache, guid, chain)
            out_glb = out_dir / f"{guid_hex}.glb"
            size = build_glb(gmdc, txtr, out_glb)

            # Bake a 96×96 WebP thumbnail from the decoded texture. Shown in
            # the picker dropdown options; the GLB drives the modal viewer.
            if txtr is not None and txtr.format in (TXTR_FMT_DXT1, TXTR_FMT_DXT3, TXTR_FMT_DXT5):
                rgba = decode_dxt(txtr.largest_mip_data, txtr.extracted_width,
                                  txtr.extracted_height, txtr.format)
                img = Image.frombytes("RGBA", (txtr.extracted_width, txtr.extracted_height), rgba)
                # Composite onto a neutral gray so transparent shoe-outline areas don't
                # blend into whatever background the option renders against.
                bg = Image.new("RGB", img.size, (180, 180, 180))
                bg.paste(img, mask=img.split()[3])
                thumb = bg.resize((96, 96), Image.LANCZOS)
                thumb.save(out_dir / f"{guid_hex}.webp", format="WebP", quality=85, method=6)
                thumb_size = thumb.size

            success += 1
            print(f"  ✓ {guid_hex} ({label}) — {chain.triangle_count} tris, "
                  f"{chain.txtr_size[0]}x{chain.txtr_size[1]} texture, {size:,} bytes",
                  file=sys.stderr)
        except ResolveError as e:
            fail += 1
            print(f"  ✗ {guid_hex} ({label}) — {e}", file=sys.stderr)
        except Exception as e:
            fail += 1
            print(f"  !! {guid_hex} ({label}) — UNEXPECTED: {type(e).__name__}: {e}", file=sys.stderr)

        manifest[guid_hex] = {
            "label": label,
            "ok": chain.gmdc_name != "",
            "has_thumbnail": thumb_size is not None,
            "gzps_name": chain.gzps_name,
            "gmdc_name": chain.gmdc_name,
            "txtr_name": chain.txtr_name,
            "txtr_size": list(chain.txtr_size),
            "triangle_count": chain.triangle_count,
        }

    elapsed = time.time() - start
    print(f"\nDone in {elapsed:.1f}s: {success} ok, {fail} failed.", file=sys.stderr)

    with open(out_dir / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Manifest → {out_dir / 'manifest.json'}", file=sys.stderr)


if __name__ == "__main__":
    main()
