#!/usr/bin/env python3
"""Extract every career in the Sims 2 Legacy Collection to a folder.

Walks each pack's objects.package, dedupes careers by GUID, and writes one
folder per career under data/extracted_careers/<pack>_<career>_<age>/.
Each folder matches the spec convention used by sims2_make_career.py.

Usage:
    python3 sims2_extract_careers.py [--output data/extracted_careers]
"""

from __future__ import annotations
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

from sims2_dbpf import (
    read_package, parse_ctss, english_strings,
    TYPE_OBJD, TYPE_CTSS, TYPE_STR,
)
from sims2_make_career import (
    LEVEL_FIELD_BCONS, OUTCOME_BCONS, ICON_INSTANCES,
    PET_LEVEL_FIELD_BCONS, PET_OUTCOME_BCONS,
    TYPE_BCON, TYPE_PNG, parse_bcon_values,
    BCON_VEHICLE_GUIDS, BCON_OUTFIT_GUIDS, BCON_TOP_MEMORY, TOP_MEMORY_PLACEHOLDER,
    BHAV_CAREER_REWARD_INST, BHAV_CAREER_REWARD_NAME, CAREER_REWARD_GUID_OFFSET,
    BHAV_UPGRADE_JOB_INST, BHAV_UPGRADE_JOB_NAME, upgrade_job_offset,
)

TYPE_BHAV = 0x42484156

HERE = Path(__file__).resolve().parent
GAME = HERE / "The Sims 2 Legacy Collection"
DEFAULT_OUT = HERE / "data" / "extracted_careers"

CAREER_MARKER = b"Tuning - Daily Wages"

# Pack code → friendly name. Only listing packs that originate careers; others
# re-ship them.
PACK_NAMES = {
    "Base": "base",
    "EP1":  "university",
    "EP3":  "ofb",
    "EP4":  "pets",
    "EP5":  "seasons",
    "EP7":  "freetime",
}

BIT_TO_DAY = [(1, "mon"), (2, "tue"), (4, "wed"), (8, "thu"),
              (16, "fri"), (32, "sat"), (64, "sun")]

# Motive baseline keys: which BCON instance holds slot-0 baseline for each.
MOTIVE_BCONS = {
    "hunger": 0x100E, "thirst": 0x100F, "comfort": 0x1010,
    "hygiene": 0x1011, "bladder": 0x1012, "energy": 0x1013,
    "fun": 0x1014, "social_public": 0x1015, "social_family": 0x1016,
    "environment": 0x1017, "mental": 0x1018,
}


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", s or "").strip("_").lower()


def mask_to_days(mask: int) -> list[str]:
    return [name for bit, name in BIT_TO_DAY if mask & bit]


def age_folder(n_levels: int) -> str:
    """Folder-suffix form. The shorter career ladder is shared between teens and elders."""
    if n_levels >= 10:
        return "adult"
    if n_levels == 4:
        return "pet"
    return "teen_elder"


def age_range(n_levels: int) -> str:
    """spec.json age_range form (CamelCase)."""
    if n_levels >= 10:
        return "Adult"
    if n_levels == 4:
        return "Pet"
    return "TeenElder"


def assign_nested(d: dict, path: tuple, value):
    cur = d
    for p in path[:-1]:
        cur = cur.setdefault(p, {})
    cur[path[-1]] = value


def find_careers():
    """Yield (pack_code, package_path, group_id, resources) once per unique GUID."""
    seen_guids = set()
    for p in sorted(GAME.rglob("*.package")):
        if p.name != "objects.package" or "/Locale/" in str(p):
            continue
        pack_code = p.relative_to(GAME).parts[0]
        try:
            pkg = read_package(p)
        except Exception as e:
            print(f"  skip {p.name}: {e}", file=sys.stderr)
            continue
        groups = defaultdict(list)
        for r in pkg.resources:
            groups[r.group_id].append(r)
        for gid, resources in groups.items():
            if not any(r.type_id == TYPE_BCON and r.data()[:len(CAREER_MARKER)] == CAREER_MARKER
                       for r in resources):
                continue
            objd = next((r for r in resources if r.type_id == TYPE_OBJD), None)
            if not objd:
                continue
            guid = struct.unpack_from("<I", objd.data(), 0x5C)[0]
            if guid in seen_guids:
                continue
            seen_guids.add(guid)
            yield pack_code, p, gid, resources


def extract_card_text(strs: list[str], i: int) -> dict | None:
    """Pull card i (0-indexed) text from STR# 0x012D.

    Card 0 lives at 19,20,21,23,25,27,29 (after header at 17, ignore at 18).
    Card i (>0) lives at base = 31 + (i-1)*12, with choices/prompt/outcomes
    at base, base+1, base+2, base+4, base+6, base+8, base+10.
    """
    if i == 0:
        if len(strs) < 31:
            return None
        choice_a, choice_b, prompt = strs[19], strs[20], strs[21]
        a_good, a_bad = strs[23], strs[25]
        b_good, b_bad = strs[27], strs[29]
    else:
        base = 31 + (i - 1) * 12
        if base + 11 >= len(strs):
            return None
        choice_a, choice_b, prompt = strs[base], strs[base + 1], strs[base + 2]
        a_good, a_bad = strs[base + 4], strs[base + 6]
        b_good, b_bad = strs[base + 8], strs[base + 10]

    if not (choice_a or choice_b or prompt):
        return None

    card = {"choice_a": choice_a, "choice_b": choice_b, "prompt": prompt}
    outcomes = {}
    for key, text in (("a_good", a_good), ("a_bad", a_bad), ("b_good", b_good), ("b_bad", b_bad)):
        if text:
            outcomes[key] = {"text": text}
    if outcomes:
        card["outcomes"] = outcomes
    return card


def normalize_skill_values(d: dict) -> dict:
    """Convert × 100 internal skill values back to visible levels."""
    out = {}
    for k, v in d.items():
        scaled = v / 100
        out[k] = int(scaled) if scaled == int(scaled) else scaled
    return out


def extract_levels(resources, n_levels: int, is_pet: bool = False) -> list[dict]:
    bcon_by_inst = {r.instance_id: r for r in resources if r.type_id == TYPE_BCON}
    titles_r = next((r for r in resources
                     if r.type_id == TYPE_STR and r.instance_id == 0x0093), None)
    titles = parse_ctss(titles_r.data()).get(0x01, []) if titles_r else []

    level_map = PET_LEVEL_FIELD_BCONS if is_pet else LEVEL_FIELD_BCONS
    outcome_map = PET_OUTCOME_BCONS if is_pet else OUTCOME_BCONS

    # STR# 0x0093 layout: slot 0 = Unemployed, slots 1..2N = male (title, desc)
    # per level, slots 2N+1..4N = female versions. Extract both; if female ==
    # male, omit the *_female field to keep specs compact.
    female_base = 1 + 2 * n_levels

    levels = []
    for i in range(n_levels):
        male_t_idx = 1 + i * 2
        male_d_idx = male_t_idx + 1
        fem_t_idx  = female_base + i * 2
        fem_d_idx  = fem_t_idx + 1
        title_male  = titles[male_t_idx] if male_t_idx < len(titles) else f"Level {i + 1}"
        desc_male   = titles[male_d_idx] if male_d_idx < len(titles) else ""
        title_female = titles[fem_t_idx]  if fem_t_idx  < len(titles) else title_male
        desc_female  = titles[fem_d_idx]  if fem_d_idx  < len(titles) else desc_male

        level = {"title": title_male, "description": desc_male}
        if title_female and title_female != title_male:
            level["title_female"] = title_female
        if desc_female and desc_female != desc_male:
            level["description_female"] = desc_female

        # Per-level tuning fields
        for inst_id, path in level_map.items():
            bcon = bcon_by_inst.get(inst_id)
            if not bcon:
                continue
            vals = parse_bcon_values(bcon.data())
            if i + 1 >= len(vals):
                continue
            v = vals[i + 1]
            if v == 0 and path[0] in ("skill_reqs", "motives"):
                continue
            assign_nested(level, path, v)

        # Outcome fields
        for inst_id, path in outcome_map.items():
            bcon = bcon_by_inst.get(inst_id)
            if not bcon:
                continue
            vals = parse_bcon_values(bcon.data())
            if i + 1 >= len(vals):
                continue
            v = vals[i + 1]
            if v == 0:
                continue
            assign_nested(level, path, v)

        # Vehicle / Outfit GUIDs (22 int16 = 11 32-bit GUID pairs).
        for inst_id, field in ((BCON_VEHICLE_GUIDS, "vehicle_guid"), (BCON_OUTFIT_GUIDS, "outfit_guid")):
            bcon = bcon_by_inst.get(inst_id)
            if not bcon:
                continue
            vals = parse_bcon_values(bcon.data())
            if 2 * (i + 1) + 1 >= len(vals):
                continue
            lo = vals[2 * (i + 1)] & 0xFFFF
            hi = vals[2 * (i + 1) + 1] & 0xFFFF
            guid = (hi << 16) | lo
            if guid:
                level[field] = f"0x{guid:08X}"

        # work_days_mask → work_days
        if "work_days_mask" in level:
            level["work_days"] = mask_to_days(level["work_days_mask"])
            del level["work_days_mask"]

        # skill_reqs and chance_card.outcomes.*.skills: ÷100 to visible levels
        if "skill_reqs" in level:
            level["skill_reqs"] = normalize_skill_values(level["skill_reqs"])
        card = level.get("chance_card") or {}
        for block in (card.get("outcomes") or {}).values():
            if isinstance(block, dict) and "skills" in block:
                block["skills"] = normalize_skill_values(block["skills"])

        levels.append(level)
    return levels


BCON_TUNING = 0x1019  # slot 0 = authoritative career level count


def extract_level_count(resources, fallback: int) -> int:
    """Authoritative level count lives in BCON 0x1019 slot 0; STR# 0x0093's
    length can include padding (e.g. base teen careers ship 5-level padding
    even though only 3 levels are populated)."""
    b = next((r for r in resources if r.type_id == TYPE_BCON and r.instance_id == BCON_TUNING), None)
    if not b:
        return fallback
    d = b.data()
    if d[64] < 1:
        return fallback
    val = struct.unpack_from("<h", d, 66)[0]
    return val if val > 0 else fallback


def extract_motives_baseline(resources) -> dict:
    bcon_by_inst = {r.instance_id: r for r in resources if r.type_id == TYPE_BCON}
    baseline = {}
    for key, inst_id in MOTIVE_BCONS.items():
        bcon = bcon_by_inst.get(inst_id)
        if not bcon:
            continue
        vals = parse_bcon_values(bcon.data())
        if vals:
            baseline[key] = vals[0]
    return baseline


def build_spec(resources, pack_code: str) -> dict:
    objd = next(r for r in resources if r.type_id == TYPE_OBJD)
    ctss = next(r for r in resources if r.type_id == TYPE_CTSS)
    guid = struct.unpack_from("<I", objd.data(), 0x5C)[0]
    name, desc = english_strings(parse_ctss(ctss.data()))

    titles_r = next((r for r in resources
                     if r.type_id == TYPE_STR and r.instance_id == 0x0093), None)
    titles = parse_ctss(titles_r.data()).get(0x01, []) if titles_r else []
    # STR# length includes EA's padding (e.g. base teen careers ship 21 slots
    # but only fill 3 levels). BCON 0x1019 slot 0 is the real count.
    n_levels = extract_level_count(resources, max(1, (len(titles) - 1) // 4))

    cc_r = next((r for r in resources
                 if r.type_id == TYPE_STR and r.instance_id == 0x012D), None)
    cc_strs = parse_ctss(cc_r.data()).get(0x01, []) if cc_r else []

    is_pet = age_range(n_levels) == "Pet"
    levels = extract_levels(resources, n_levels, is_pet=is_pet)

    # Merge chance card text into each level's chance_card. The outcome BCON
    # extractor already populated levels[i]['chance_card']['outcomes'][...] with
    # numeric fields (money/job_level/skills); we add choice/prompt/text on top.
    for i in range(n_levels):
        card_text = extract_card_text(cc_strs, i)
        if not card_text:
            continue
        card = levels[i].setdefault("chance_card", {})
        for k in ("choice_a", "choice_b", "prompt"):
            card[k] = card_text[k]
        for key, block in (card_text.get("outcomes") or {}).items():
            existing = card.setdefault("outcomes", {}).setdefault(key, {})
            existing["text"] = block["text"]

    # CTSS description is omitted — EA ships "blank description" placeholder in
    # every career, and the player-facing intro comes from level 1's description.
    _ = desc
    spec = {
        "name": name or "",
        "age_range": age_range(n_levels),
        "handle": "EA",
        "guid": f"0x{guid:08X}",
    }
    # Optional top-level fields — only emit if non-default.
    if len(cc_strs) > 17 and cc_strs[17] and cc_strs[17] != "$Me":
        spec["header"] = cc_strs[17]
    if len(cc_strs) > 18 and cc_strs[18] and cc_strs[18] != "Ignore":
        spec["ignore_text"] = cc_strs[18]

    # BHAV at instance 0x1001 is either CT - Career Reward (adult/pet) or
    # CT - Upgrade Job to Adult (teen/elder). Differentiate by name; extract
    # the embedded GUID at the matching offset.
    for r in resources:
        if r.type_id != TYPE_BHAV or r.instance_id != BHAV_CAREER_REWARD_INST:
            continue
        d = r.data()
        name_bhav = bytes(d[:64]).rstrip(b"\x00").decode("ascii", errors="replace")
        if name_bhav == BHAV_CAREER_REWARD_NAME and len(d) >= CAREER_REWARD_GUID_OFFSET + 4:
            reward = struct.unpack_from("<I", d, CAREER_REWARD_GUID_OFFSET)[0]
            if reward:
                spec["career_reward_guid"] = f"0x{reward:08X}"
        elif name_bhav == BHAV_UPGRADE_JOB_NAME:
            off = upgrade_job_offset(d)
            if off is not None and len(d) >= off + 4:
                upgrade = struct.unpack_from("<I", d, off)[0]
                if upgrade:
                    spec["upgrades_to_guid"] = f"0x{upgrade:08X}"
        break

    # Top Memory token GUID (BCON 0x1058: 2 int16 = 32-bit GUID).
    tm = next((r for r in resources if r.type_id == TYPE_BCON and r.instance_id == BCON_TOP_MEMORY), None)
    if tm:
        tm_vals = parse_bcon_values(tm.data())
        if list(tm_vals[:2]) != list(TOP_MEMORY_PLACEHOLDER):
            lo = tm_vals[0] & 0xFFFF
            hi = tm_vals[1] & 0xFFFF
            top_memory_guid = (hi << 16) | lo
            if top_memory_guid:
                spec["career_top_memory_guid"] = f"0x{top_memory_guid:08X}"

    spec["motives_baseline"] = extract_motives_baseline(resources)
    spec["levels"] = levels
    return spec


def save_icons(resources, out_dir: Path) -> int:
    """Save icons as PNG. EA ships icons as TGA; convert via PIL on the way out."""
    import io
    from PIL import Image
    inst_to_role = {v: k for k, v in ICON_INSTANCES.items()}
    written = 0
    for r in resources:
        if r.type_id != TYPE_PNG:
            continue
        role = inst_to_role.get(r.instance_id, f"extra_{r.instance_id:02d}")
        data = r.data()
        out_path = out_dir / f"{role}.png"
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            out_path.write_bytes(data)
        else:
            try:
                Image.open(io.BytesIO(data)).save(out_path, format="PNG")
            except Exception as e:
                fallback = out_dir / f"{role}.bin"
                fallback.write_bytes(data)
                print(f"  warn: {out_dir.name}/{role} not decodable ({e}); saved raw as {fallback.name}", file=sys.stderr)
                continue
        written += 1
    return written


def main(argv: list[str]) -> int:
    out_root = DEFAULT_OUT
    if "--output" in argv:
        out_root = Path(argv[argv.index("--output") + 1])
    out_root.mkdir(parents=True, exist_ok=True)

    written = 0
    for pack_code, pkg_path, gid, resources in find_careers():
        spec = build_spec(resources, pack_code)
        pack_name = PACK_NAMES.get(pack_code, pack_code.lower())
        folder = f"{pack_name}_{slug(spec['name'])}_{age_folder(len(spec['levels']))}"
        career_dir = out_root / folder
        career_dir.mkdir(parents=True, exist_ok=True)
        with open(career_dir / "spec.json", "w") as f:
            json.dump(spec, f, indent=2, ensure_ascii=False)
        n_icons = save_icons(resources, career_dir)
        print(f"  {folder}  ({spec['guid']}, {len(spec['levels'])} levels, {n_icons} icons)")
        written += 1
    print(f"\nWrote {written} careers under {out_root}/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
