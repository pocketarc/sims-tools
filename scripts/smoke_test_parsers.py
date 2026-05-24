"""Smoke test the new sims2_dbpf parsers (parse_3idr, parse_cpf, extract_scenegraph_name, extract_referenced_names)."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import (  # noqa: E402
    read_package,
    parse_3idr,
    parse_cpf,
    parse_filelinks,
    extract_scenegraph_name,
    extract_referenced_names,
    TYPE_3IDR,
    TYPE_GZPS,
    TYPE_SHPE,
    TYPE_GMND,
    TYPE_GMDC,
    TYPE_CRES,
    TYPE_TXMT,
)

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"

# Test 1: parse_3idr on outfit OBJD group
print("Test 1: parse_3idr on outfit group 0x7FB21ACD")
pkg = read_package(GAME / "Base/TSData/Res/Objects/objects.package")
for r in pkg.resources:
    if r.group_id == 0x7FB21ACD and r.type_id == TYPE_3IDR and r.instance_id == 1:
        entries = parse_3idr(r.data())
        print(f"  variant 1 → {len(entries)} entries (expected 12)")
        assert len(entries) == 12
        assert entries[0].type_id == TYPE_CRES
        assert entries[1].type_id == TYPE_GZPS
        print(f"  first entry: CRES group=0x{entries[0].group_id:08X} instance=0x{entries[0].instance_id:08X}")
        break

# Test 2: parse_cpf (XML) on the outfit CPF
print("\nTest 2: parse_cpf (XML form) on outfit CPF 0xAC598EAC instance 0x1")
for r in pkg.resources:
    if r.group_id == 0x7FB21ACD and r.type_id == 0xAC598EAC and r.instance_id == 1:
        props = parse_cpf(r.data())
        print(f"  {len(props)} properties parsed")
        assert props.get("age") == 8
        assert props.get("gender") == 1
        assert props.get("skeletonkeyidx") == 9
        print(f"  age={props.get('age')}, gender={props.get('gender')}, skeletonkeyidx={props.get('skeletonkeyidx')}")
        break

# Test 3: parse_cpf (binary) on a clothing GZPS in Skins.package
print("\nTest 3: parse_cpf (binary form) on GZPS 0x2C17B74A/0x6D8DB2A3")
skins = read_package(GAME / "Base/TSData/Res/Catalog/Skins/Skins.package")
for r in skins.resources:
    if r.type_id == TYPE_GZPS and r.group_id == 0x2C17B74A and r.instance_id == 0x6D8DB2A3:
        props = parse_cpf(r.data())
        print(f"  {len(props)} properties parsed")
        assert props.get("name") == "afbodyslicksuit_red"
        assert props.get("type") == "skin"
        print(f"  name={props.get('name')!r}, type={props.get('type')!r}, outfit={props.get('outfit')}")
        break

# Test 4: extract_scenegraph_name on SHPE/GMND/GMDC
print("\nTest 4: extract_scenegraph_name on SHPE/GMND/GMDC")
test_cases = [
    (GAME / "Base/TSData/Res/Sims3D/Sims05.package", TYPE_SHPE, 0xFF1E5B6A, 0x5CB1A725, "afBodySlickSuit_untagged0_shpe"),
    (GAME / "Base/TSData/Res/Sims3D/Sims04.package", TYPE_GMND, 0xFF51963B, 0x5475C547, "afBodySlickSuit_tslocator_gmnd"),
    (GAME / "Base/TSData/Res/Sims3D/Sims03.package", TYPE_GMDC, 0xFF440A26, 0xF6D12D4B, "afBodySlickSuitLOD15_tslocator_gmdc"),
]
for pkg_path, tid, iid, ihi, expected_name in test_cases:
    p = read_package(pkg_path)
    for r in p.resources:
        if r.type_id == tid and r.instance_id == iid and r.instance_hi == ihi:
            name = extract_scenegraph_name(r.data())
            ok = "✓" if name == expected_name else "✗"
            print(f"  {ok} {pkg_path.name}: extracted {name!r}")
            break

# Test 5: extract_referenced_names — SHPE should reference a GMND
print("\nTest 5: extract_referenced_names — SHPE → GMND")
p = read_package(GAME / "Base/TSData/Res/Sims3D/Sims05.package")
for r in p.resources:
    if r.type_id == TYPE_SHPE and r.instance_id == 0xFF1E5B6A and r.instance_hi == 0x5CB1A725:
        gmnd_refs = extract_referenced_names(r.data(), "_gmnd")
        print(f"  SHPE references _gmnd: {gmnd_refs}")
        # The SHPE's own name also ends in _gmnd-adjacent — filter to the actual reference
        # Expected: "afBodySlickSuit_tslocator_gmnd"
        break

# Test 6: GMND should reference a GMDC via FileLinks (not by name)
print("\nTest 6: parse_filelinks — GMND → GMDC")
p = read_package(GAME / "Base/TSData/Res/Sims3D/Sims04.package")
for r in p.resources:
    if r.type_id == TYPE_GMND and r.instance_id == 0xFF51963B and r.instance_hi == 0x5475C547:
        links = parse_filelinks(r.data())
        print(f"  GMND has {len(links)} FileLinks:")
        for l in links:
            from sims2_dbpf import KNOWN_TYPES
            tname = KNOWN_TYPES.get(l.type_id, f"0x{l.type_id:08X}")
            print(f"    {tname} group=0x{l.group_id:08X} instance=0x{l.instance_id:08X} ihi=0x{l.instance_hi:08X}")
        assert any(l.type_id == TYPE_GMDC for l in links), "GMND should link to a GMDC"
        break

print("\nAll smoke tests done.")
