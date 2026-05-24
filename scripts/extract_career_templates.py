#!/usr/bin/env python3
"""Build career template .packages by merging Base + every EP/SP layer.

Reproduces the in-memory "effective" resource view the game ends up with for
the EA Law Enforcement / Pets Security careers. Single-EP extraction misses
resources that an earlier layer shipped and a later one didn't override (most
notably the Base game's SLOT 0x0080), so custom careers built from a single-
layer template have gaps the EP-version JobDataGlobals trees trip on.

Output:
  data/templates/teen_elder.package  (LE teen/elder, group 0x7F3969B0)
  data/templates/adult.package       (LE adult,      group 0x7F05D903)
  data/templates/pet.package         (Pets Security, group 0x7FE5FE77)
"""
from __future__ import annotations
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sims2_dbpf import read_package, write_package, Package

HERE = Path(__file__).resolve().parent
GAME = HERE.parent / "The Sims 2 Legacy Collection"
TEMPLATE_DIR = HERE.parent / "data" / "templates"

LAYERS = ["Base", "EP1", "EP2", "EP3", "EP4", "EP5", "EP6", "EP7", "EP8", "EP9",
          "SP1", "SP2", "SP4", "SP5", "SP6", "SP7"]

GROUPS = {
    0x7F3969B0: "teen_elder.package",  # Law Enforcement teen/elder
    0x7F05D903: "adult.package",       # Law Enforcement adult
    0x7FE5FE77: "pet.package",         # Pets Security
}


def build_template(group_id: int, out_filename: str) -> None:
    merged: dict = {}
    contributing: list[str] = []
    for layer in LAYERS:
        pkg_path = GAME / layer / "TSData/Res/Objects/objects.package"
        if not pkg_path.exists():
            continue
        pkg = read_package(pkg_path)
        before = len(merged)
        for r in pkg.resources:
            if r.group_id != group_id:
                continue
            key = (r.type_id, r.instance_id, r.instance_hi)
            # Decompress immediately so write_package can serialize it.
            r._raw = r.data()
            r.compressed_length = 0
            merged[key] = r
        delta = len(merged) - before
        if delta or layer == LAYERS[0]:
            contributing.append(f"{layer}(+{delta})")

    out_path = TEMPLATE_DIR / out_filename
    if out_path.exists():
        shutil.copy(out_path, out_path.with_suffix(out_path.suffix + ".bak"))
    new_pkg = Package(path=out_path, header={}, resources=list(merged.values()))
    write_package(new_pkg, out_path)
    print(f"{out_filename}: {len(merged)} resources from {', '.join(contributing)}")


def main() -> int:
    if not GAME.exists():
        print(f"error: game directory not found: {GAME}", file=sys.stderr)
        return 1
    TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)
    for group_id, filename in GROUPS.items():
        build_template(group_id, filename)
    return 0


if __name__ == "__main__":
    sys.exit(main())
