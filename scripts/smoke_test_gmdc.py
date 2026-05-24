"""Smoke test GMDC parser on afBodySlickSuit LOD0 GMDC."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import (  # noqa: E402
    read_package,
    parse_gmdc,
    TYPE_GMDC,
    GMDC_ATTR_POSITIONS,
    GMDC_ATTR_NORMALS,
    GMDC_ATTR_TEXCOORDS,
)

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"

# The GMDC the GMND points to (high-quality LOD0)
# group=0x1C0532FA instance=0xFF3B140A ihi=0x6088481F
# Need to find which package contains it. Sweep Sims3D.

target_key = (TYPE_GMDC, 0x1C0532FA, 0xFF3B140A, 0x6088481F)
sims3d = GAME / "Base" / "TSData" / "Res" / "Sims3D"

found = None
for pkg_path in sorted(sims3d.glob("*.package")):
    try:
        pkg = read_package(pkg_path)
    except Exception:
        continue
    for r in pkg.resources:
        if (r.type_id, r.group_id, r.instance_id, r.instance_hi) == target_key:
            found = (pkg_path, r)
            break
    if found:
        break

if not found:
    print("Target GMDC not in Sims3D. Sweeping wider...")
    for pkg_path in sorted(GAME.rglob("*.package")):
        try:
            pkg = read_package(pkg_path)
        except Exception:
            continue
        for r in pkg.resources:
            if (r.type_id, r.group_id, r.instance_id, r.instance_hi) == target_key:
                found = (pkg_path, r)
                break
        if found:
            break

if not found:
    print("GMDC not found anywhere!")
    sys.exit(1)

pkg_path, r = found
print(f"GMDC found in {pkg_path.relative_to(GAME)} (size {r.length} compressed)")
data = r.data()
print(f"Decompressed: {len(data)} bytes\n")

gmdc = parse_gmdc(data)
if gmdc is None:
    print("Parse failed!")
    sys.exit(1)

print(f"Name: {gmdc.name}")
print(f"Version: {gmdc.version}")
print(f"Attribute buffers: {len(gmdc.attribute_buffers)}")
for i, buf in enumerate(gmdc.attribute_buffers):
    name = {
        GMDC_ATTR_POSITIONS: "POSITIONS",
        GMDC_ATTR_NORMALS:   "NORMALS",
        GMDC_ATTR_TEXCOORDS: "TEXCOORDS",
    }.get(buf.binding_type, f"0x{buf.binding_type:08X}")
    fmt = {0: "F32_SCALAR", 1: "F32_VEC2", 2: "F32_VEC3", 4: "U8_VEC4"}.get(buf.block_format, "?")
    idx = {0: "Main", 1: "Norms", 2: "UV", 3: "None"}.get(buf.index_set, "?")
    n_elements = len(buf.data) // max(buf.element_size, 1)
    print(f"  [{i:2}] {name:12} slot={buf.binding_slot} fmt={fmt:9} idx={idx:5} elements={n_elements} refs={len(buf.references)}")

print(f"\nAttribute groups: {len(gmdc.attribute_groups)}")
for i, grp in enumerate(gmdc.attribute_groups):
    print(f"  [{i}] attrs={grp.attributes} num_elements={grp.number_elements} "
          f"v_idx={len(grp.vertex_indices)} n_idx={len(grp.normal_indices)} uv_idx={len(grp.uv_indices)}")

print(f"\nMeshes: {len(gmdc.meshes)}")
for i, mesh in enumerate(gmdc.meshes):
    prim = {0: "Points", 1: "Lines", 2: "Triangles"}.get(mesh.primitive_type, "?")
    print(f"  [{i}] {mesh.name!r} prim={prim} group_idx={mesh.attribute_group_index} indices={len(mesh.indices)} bones={len(mesh.bone_references)}")
