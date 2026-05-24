"""Check if EP9's objects.package contains items from all packs (Glamour Life, IKEA, etc.)."""
import sys
from pathlib import Path
sys.path.insert(0, "/Users/bruno/Life")
from sims2_dbpf import read_package, TYPE_CTSS, parse_ctss, english_strings

PKG = Path("/Users/bruno/Downloads/The Sims 2 Legacy Collection/EP9/TSData/Res/Objects/objects.package")
pkg = read_package(PKG)
ctsses = pkg.by_type(TYPE_CTSS)

# Build set of all names in EP9
all_names = set()
for r in ctsses:
    try:
        name, _ = english_strings(parse_ctss(r.data()))
        if name:
            all_names.add(name.strip())
    except Exception:
        pass

print(f"EP9 distinct names: {len(all_names)}")

# Probe for items known to be in each pack
probes = {
    "Glamour Life Stuff (SP2)": [
        "Bureaucratic Bureau by Well Bred and Co.",
        "Banquet of Six by Well Bred and Co.",
        "Pampered Sounds Stereo",
    ],
    "IKEA Home Stuff (SP8?)": [
        "EKTORP Sofa",
        "BILLY Bookcase",
        "POÄNG Armchair",
        "MALM",
    ],
    "Mansion & Garden Stuff (SP9?)": [
        "You got Sol",
        "Tope-O-Rama",
        "Equine",
    ],
    "Apartment Life (EP8)": [
        "Murphy Bed",
        "Trash-Tahk Trash Chute",
        "Pearson 206 SimRanger",
    ],
    "FreeTime (EP7)": [
        "Upright Pottery Wheel",
        "The BOB 3942",
        "Side Pocket Pool Table",
    ],
    "Family Fun Stuff (SP1)": [
        "The Castle Keep Toybox",
        "Toyboxtopus",
    ],
    "Celebration! Stuff (SP4?)": [
        "I Showed Up Arch",
        "Hey Hey Part-ay",
    ],
    "H&M Fashion Stuff (SP5?)": [
        "Zecutine's \"Stand Me Up\" Mannequin",
        "Color Me Sold! Banner",
    ],
    "Teen Style Stuff (SP6?)": [
        "Fun in the Sun",
        "Darkness",
    ],
    "Kitchen & Bath Stuff (SP7)": [
        "You Got Feets Stove",
        "Big and Brown Dishwasher",
    ],
}

for pack, names in probes.items():
    print(f"\n{pack}:")
    for n in names:
        # Look for exact match first, then substring
        if n in all_names:
            print(f"  ✓ EXACT: {n}")
        else:
            substrs = [an for an in all_names if n.lower() in an.lower()]
            if substrs:
                print(f"  ~ SUBSTR ({len(substrs)}): {substrs[0][:60]}")
            else:
                print(f"  ✗ MISSING: {n}")
