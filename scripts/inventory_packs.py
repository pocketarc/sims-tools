"""For each pack directory, find its objects.package and dump a few item names
to identify which pack it corresponds to in the DB."""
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
    try:
        pkg = read_package(pkg_path)
    except Exception as e:
        print(f"{d}: ERROR {e}")
        continue
    ctsses = pkg.by_type(TYPE_CTSS)
    sample_names = []
    for r in ctsses[:300]:
        try:
            name, _ = english_strings(parse_ctss(r.data()))
            if name and "Translation" not in name and not name.startswith("NPC") and "batch" not in name.lower():
                sample_names.append(name)
                if len(sample_names) >= 5:
                    break
        except Exception:
            pass
    print(f"{d}: {len(ctsses)} CTSS resources")
    for n in sample_names:
        print(f"  - {n[:70]}")
