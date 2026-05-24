#!/usr/bin/env python3
"""Pick a random 32-bit GUID that doesn't collide with any installed Sims 2 OBJD.

EA's GUID space is sparse (~10k of 4 billion taken), so a random pick is almost
always free. This script does the belt-and-suspenders check: walks every OBJD
in the Legacy Collection install (cached after first run to data/known_guids.txt)
and rejects any random pick that collides.

Usage:
    python3 sims2_pick_guid.py             # pick one
    python3 sims2_pick_guid.py --count 5   # pick five
    python3 sims2_pick_guid.py --rebuild   # rebuild GUID cache from scratch
"""

from __future__ import annotations
import secrets
import struct
import sys
from pathlib import Path

from sims2_dbpf import read_package, TYPE_OBJD

HERE = Path(__file__).resolve().parent
GAME_ROOT = HERE / "The Sims 2 Legacy Collection"
CACHE = HERE / "data" / "known_guids.txt"

# Filename patterns that hold OBJDs. Locale-specific Objects.package files only
# carry translation strings; skip them.
OBJD_PACKAGE_NAMES = {"objects.package", "spobjects.package"}
OBJD_PACKAGE_PREFIX = "objects"  # matches Objects00.package, Objects01.package, ...


def is_objd_package(path: Path) -> bool:
    if "/Locale/" in str(path) or "/locale/" in str(path):
        return False
    name = path.name.lower()
    if name in OBJD_PACKAGE_NAMES:
        return True
    if name.startswith(OBJD_PACKAGE_PREFIX) and name.endswith(".package"):
        # Objects00.package ... Objects09.package
        return True
    return False


def scan_known_guids() -> set[int]:
    guids: set[int] = set()
    if not GAME_ROOT.exists():
        print(f"warn: game root not found at {GAME_ROOT}", file=sys.stderr)
        return guids
    for path in sorted(GAME_ROOT.rglob("*.package")):
        if not is_objd_package(path):
            continue
        try:
            pkg = read_package(path)
        except Exception as e:
            print(f"  skip {path.name}: {e}", file=sys.stderr)
            continue
        n_before = len(guids)
        for r in pkg.resources:
            if r.type_id != TYPE_OBJD:
                continue
            data = r.data()
            if len(data) >= 0x60:
                guid = struct.unpack_from("<I", data, 0x5C)[0]
                if guid:
                    guids.add(guid)
        added = len(guids) - n_before
        print(f"  {path.relative_to(GAME_ROOT)}: +{added}", file=sys.stderr)
    return guids


def load_known_guids(rebuild: bool = False) -> set[int]:
    if not rebuild and CACHE.exists():
        with open(CACHE) as f:
            return {int(line.strip(), 16) for line in f if line.strip()}
    print(f"Building GUID cache from {GAME_ROOT} ...", file=sys.stderr)
    guids = scan_known_guids()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE, "w") as f:
        for g in sorted(guids):
            f.write(f"{g:08x}\n")
    print(f"Wrote {len(guids)} GUIDs to {CACHE}", file=sys.stderr)
    return guids


def pick(known: set[int]) -> int:
    while True:
        g = secrets.randbits(32)
        if g and g not in known:
            return g


def main(argv: list[str]) -> int:
    rebuild = "--rebuild" in argv
    count = 1
    if "--count" in argv:
        count = int(argv[argv.index("--count") + 1])
    known = load_known_guids(rebuild=rebuild)
    print(f"# {len(known)} known EA GUIDs loaded", file=sys.stderr)
    for _ in range(count):
        print(f"0x{pick(known):08X}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
