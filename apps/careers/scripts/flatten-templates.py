#!/usr/bin/env python3
"""Decompress the 3 baseline career templates so the browser doesn't need a QFS codec.

Round-trips each template through sims2_dbpf.read_package + write_package — the
writer already emits everything uncompressed and skips CompDIR, so the result is
a fully-flat .package that readPackage() in the TS port can consume directly.

Run once whenever data/templates/*.package change. Output committed to
apps/careers/scripts/flat_templates/.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIMS2_ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(SIMS2_ROOT))

from sims2_dbpf import read_package, write_package  # noqa: E402

SRC = SIMS2_ROOT / "data" / "templates"
DST = HERE / "flat_templates"


def main() -> int:
    if not SRC.is_dir():
        print(f"error: source dir not found: {SRC}", file=sys.stderr)
        return 1

    DST.mkdir(parents=True, exist_ok=True)

    for name in ("adult", "teen_elder", "pet"):
        src = SRC / f"{name}.package"
        if not src.exists():
            print(f"warn: missing {src}", file=sys.stderr)
            continue
        pkg = read_package(src)
        dst = DST / f"{name}.package"
        write_package(pkg, dst)
        print(f"flattened {src.name} -> {dst.relative_to(HERE.parent)}  ({dst.stat().st_size:,} bytes)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
