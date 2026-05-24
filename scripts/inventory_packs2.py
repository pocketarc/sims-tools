"""Look at the LAST few items in each pack's catalog to identify which pack."""
import sys
from pathlib import Path
sys.path.insert(0, "/Users/bruno/Life")
from sims2_dbpf import read_package, TYPE_CTSS, parse_ctss, english_strings

ROOT = Path("/Users/bruno/Downloads/The Sims 2 Legacy Collection")
dirs = ["Base"] + [f"EP{i}" for i in range(1, 10)] + ["SP1", "SP2", "SP4", "SP5", "SP6", "SP7"]

for d in dirs:
    pkg_path = ROOT / d / "TSData" / "Res" / "Objects" / "objects.package"
    if not pkg_path.exists():
        print(f"{d}: NO objects.package")
        continue
    pkg = read_package(pkg_path)
    ctsses = pkg.by_type(TYPE_CTSS)
    # Read the LAST 6 CTSSes
    samples = []
    for r in reversed(ctsses):
        try:
            name, _ = english_strings(parse_ctss(r.data()))
            if name and "Translation" not in name and "batch" not in name.lower() \
                    and not name.startswith("NPC") and not name.startswith("Template"):
                samples.append(name)
                if len(samples) >= 6:
                    break
        except Exception:
            pass
    print(f"{d}: {len(ctsses)} CTSS")
    for n in samples:
        print(f"  - {n[:70]}")
