"""Dump the full XML CPF content of the outfit's resource(s) in group 0x7FB21ACD."""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sims2_dbpf import read_package  # noqa: E402

GAME = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
PKG = GAME / "Base" / "TSData" / "Res" / "Objects" / "objects.package"
GROUP = 0x7FB21ACD

TYPE_XHTN = 0xAC598EAC  # tentative — content is XML CPF
TYPE_TTAS = 0xAC506764  # tentative — string lookup table

pkg = read_package(PKG)
for r in pkg.resources:
    if r.group_id != GROUP:
        continue
    if r.type_id == TYPE_XHTN:
        data = r.data()
        print(f"=== 0xAC598EAC instance 0x{r.instance_id:08X} ({len(data)} bytes) ===")
        # Just decode as latin1 (XML is ASCII anyway)
        print(data.decode("latin1", errors="replace"))
        print()
