#!/usr/bin/env python3
"""Build a Sims 2 career .package from a career folder.

A career folder contains spec.json plus optional medium.png / banner.png /
small_a.png / small_b.png. The script overlays the spec onto a baseline template
package (Halloween Store Clerk by default); anything the spec omits stays as
the template's value. Icons load by filename convention from the folder.

Usage:
    python3 sims2_make_career.py <career_dir> [<output.package>] [--template PATH]

If <output.package> is omitted, writes <career_dir>.package next to the folder.
"""

from __future__ import annotations
import json
import re
import struct
import sys
from pathlib import Path

from sims2_dbpf import (
    read_package, write_package, Package, Resource,
    TYPE_OBJD, TYPE_CTSS, TYPE_STR, parse_ctss,
)
from sims2_pick_guid import load_known_guids, pick

HERE = Path(__file__).resolve().parent
DEFAULT_HANDLE = "PocketArC"

# Age-range-specific templates, extracted from EA base careers. Each template
# carries the correct BCON names for its career type — important because the
# game reads BCONs by name (so a pet career built from an adult template would
# have BCONs named "Skill Req - Cooking" etc. that pets don't understand).
TEMPLATE_DIR = HERE / "data" / "templates"
TEMPLATES = {
    "adult":      TEMPLATE_DIR / "adult.package",       # Law Enforcement adult
    "teen_elder": TEMPLATE_DIR / "teen_elder.package",  # Law Enforcement teen/elder
    "pet":        TEMPLATE_DIR / "pet.package",         # Pets Security
}


def default_template_for(spec: dict) -> Path:
    age = (spec.get("age_range") or "").lower()
    if age == "pet":
        return TEMPLATES["pet"]
    if age == "adult":
        return TEMPLATES["adult"]
    return TEMPLATES["teen_elder"]

TYPE_BCON = 0x42434F4E
TYPE_BHAV = 0x42484156
TYPE_NREF = 0x4E524546
TYPE_PNG  = 0x856DDBAC

# 'CT - Career Reward' BHAV lives at instance 0x1001 in EA adult and pet career
# templates (teen/elder doesn't carry one, since EA teen/elder careers don't
# give rewards). The BHAV is otherwise identical across careers; the 4-byte
# reward object GUID is embedded as a literal at body offset 0x086.
BHAV_CAREER_REWARD_INST = 0x1001
BHAV_CAREER_REWARD_NAME = "CT - Career Reward"
CAREER_REWARD_GUID_OFFSET = 0x086

# 'CT - Upgrade Job to Adult' BHAV — also at instance 0x1001 but only in teen/
# elder careers (replaces the Career Reward slot). When a teen Sim ages up, the
# game auto-transfers them to the adult career identified here. The 4-byte GUID
# offset depends on BHAV format: 0x8007 (Base game) uses 0x6A, 0x8009 (EP5+)
# uses 0x6B because the newer format inserts one extra byte before the literal.
BHAV_UPGRADE_JOB_INST = 0x1001
BHAV_UPGRADE_JOB_NAME = "CT - Upgrade Job to Adult"
UPGRADE_JOB_GUID_OFFSET_BY_FORMAT = {0x8007: 0x06A, 0x8009: 0x06B}


def upgrade_job_offset(bhav_data: bytes) -> int | None:
    fmt = struct.unpack_from("<H", bhav_data, 64)[0]
    return UPGRADE_JOB_GUID_OFFSET_BY_FORMAT.get(fmt)

CTSS_INSTANCE     = 0x07D0
STR_LEVEL_TITLES  = 0x0093
STR_CHANCE_CARDS  = 0x012D

# BCONs whose values are 22 int16 = 11 32-bit GUIDs (one per level slot;
# slot 0 = unemployed). Separate handling from regular per-level BCONs.
BCON_VEHICLE_GUIDS = 0x100C
BCON_OUTFIT_GUIDS  = 0x1055
BCON_CHANCE_CARD_LEVELS = 0x1057  # per-level boolean: card present at this level?
BCON_TOP_MEMORY = 0x1058          # 2 int16 = 32-bit GUID of memory given at top of career

# "Tuning" BCON (name literally "Tuning"). Slot 0 = total career level count;
# read by the CT - Career Reward BHAV to gate reward unlock. Remaining slots
# carry other unknowns we don't model.
BCON_LEVEL_COUNT = 0x1019

# Halloween Store Clerk (a known-working community career) ships this exact
# placeholder for Top Memory: [0, 1] = GUID 0x00010000, a non-existent memory.
# It satisfies the EP-version Functional - Load tree reading the BCON without
# inheriting the template career's real top memory (which would award e.g.
# "became top of Law Enforcement" on our Demonology careers).
TOP_MEMORY_PLACEHOLDER = [0, 1]

# Icon role → resource instance ID. Standard sizes:
#   medium=36×36, banner=120×27, small_a/small_b=14×14, white=24×24 silhouette.
# Halloween template ships 1-4; instance 5 is added when the spec supplies it.
ICON_INSTANCES = {
    "medium":  1,
    "banner":  2,
    "small_a": 3,
    "small_b": 4,
    "white":   5,
}

# Each BCON in this map holds 11 int16 values: slot 0 is unused / "unemployed",
# slots 1..10 are job levels. The builder pulls slot 1..N from spec["levels"].
LEVEL_FIELD_BCONS: dict[int, tuple] = {
    0x1000: ("pay",),
    0x1001: ("start_hour",),
    0x1002: ("hours_per_day",),
    0x1003: ("family_friends",),
    0x101A: ("work_days_mask",),
    0x101B: ("chance_card_frequency",),
    0x1054: ("pto",),
    0x100D: ("life_score",),
    0x1004: ("skill_reqs", "cooking"),
    0x1005: ("skill_reqs", "mechanical"),
    0x1006: ("skill_reqs", "body"),
    0x1007: ("skill_reqs", "charisma"),
    0x1008: ("skill_reqs", "creativity"),
    0x1009: ("skill_reqs", "logic"),
    0x100A: ("skill_reqs", "gardening"),
    0x100B: ("skill_reqs", "cleaning"),
    0x100E: ("motives", "hunger"),
    0x100F: ("motives", "thirst"),
    0x1010: ("motives", "comfort"),
    0x1011: ("motives", "hygiene"),
    0x1012: ("motives", "bladder"),
    0x1013: ("motives", "energy"),
    0x1014: ("motives", "fun"),
    0x1015: ("motives", "social_public"),
    0x1016: ("motives", "social_family"),
    0x1017: ("motives", "environment"),
    0x1018: ("motives", "mental"),
}

# Chance card outcome BCONs (shared text across cards, per-level numeric effects).
OUTCOME_BCONS: dict[int, tuple] = {
    0x102C: ("chance_card", "outcomes", "a_good", "money"),
    0x102D: ("chance_card", "outcomes", "a_good", "job_level"),
    0x102E: ("chance_card", "outcomes", "a_good", "skills", "cooking"),
    0x102F: ("chance_card", "outcomes", "a_good", "skills", "mechanical"),
    0x1030: ("chance_card", "outcomes", "a_good", "skills", "body"),
    0x1031: ("chance_card", "outcomes", "a_good", "skills", "charisma"),
    0x1032: ("chance_card", "outcomes", "a_good", "skills", "creativity"),
    0x1033: ("chance_card", "outcomes", "a_good", "skills", "logic"),
    0x1034: ("chance_card", "outcomes", "a_good", "skills", "gardening"),
    0x1035: ("chance_card", "outcomes", "a_good", "skills", "cleaning"),
    0x1036: ("chance_card", "outcomes", "a_bad", "money"),
    0x1037: ("chance_card", "outcomes", "a_bad", "job_level"),
    0x1038: ("chance_card", "outcomes", "a_bad", "skills", "cooking"),
    0x1039: ("chance_card", "outcomes", "a_bad", "skills", "mechanical"),
    0x103A: ("chance_card", "outcomes", "a_bad", "skills", "body"),
    0x103B: ("chance_card", "outcomes", "a_bad", "skills", "charisma"),
    0x103C: ("chance_card", "outcomes", "a_bad", "skills", "creativity"),
    0x103D: ("chance_card", "outcomes", "a_bad", "skills", "logic"),
    0x103E: ("chance_card", "outcomes", "a_bad", "skills", "gardening"),
    0x103F: ("chance_card", "outcomes", "a_bad", "skills", "cleaning"),
    0x1040: ("chance_card", "outcomes", "b_good", "money"),
    0x1041: ("chance_card", "outcomes", "b_good", "job_level"),
    0x1042: ("chance_card", "outcomes", "b_good", "skills", "cooking"),
    0x1043: ("chance_card", "outcomes", "b_good", "skills", "mechanical"),
    0x1044: ("chance_card", "outcomes", "b_good", "skills", "body"),
    0x1045: ("chance_card", "outcomes", "b_good", "skills", "charisma"),
    0x1046: ("chance_card", "outcomes", "b_good", "skills", "creativity"),
    0x1047: ("chance_card", "outcomes", "b_good", "skills", "logic"),
    0x1048: ("chance_card", "outcomes", "b_good", "skills", "gardening"),
    0x1049: ("chance_card", "outcomes", "b_good", "skills", "cleaning"),
    0x104A: ("chance_card", "outcomes", "b_bad", "money"),
    0x104B: ("chance_card", "outcomes", "b_bad", "job_level"),
    0x104C: ("chance_card", "outcomes", "b_bad", "skills", "cooking"),
    0x104D: ("chance_card", "outcomes", "b_bad", "skills", "mechanical"),
    0x104E: ("chance_card", "outcomes", "b_bad", "skills", "body"),
    0x104F: ("chance_card", "outcomes", "b_bad", "skills", "charisma"),
    0x1050: ("chance_card", "outcomes", "b_bad", "skills", "creativity"),
    0x1051: ("chance_card", "outcomes", "b_bad", "skills", "logic"),
    0x1052: ("chance_card", "outcomes", "b_bad", "skills", "gardening"),
    0x1053: ("chance_card", "outcomes", "b_bad", "skills", "cleaning"),
}

# Pet careers reuse some of the same instance IDs for different semantics: pets
# have no skills, so the "skill" outcome slots are repurposed. Two new fields:
# `chance_of_success_a/b` — probability the picked choice resolves to good (0-100).
PET_LEVEL_FIELD_BCONS: dict[int, tuple] = {
    0x1000: ("pay",),
    0x1001: ("start_hour",),
    0x1002: ("hours_per_day",),
    0x1003: ("family_friends",),
    0x1004: ("needed_commands",),
    0x1005: ("pay_cat",),
    0x101A: ("work_days_mask",),
    0x101B: ("chance_card_frequency",),
    0x1054: ("pto",),
    0x100E: ("motives", "hunger"),
    0x100F: ("motives", "thirst"),
    0x1010: ("motives", "comfort"),
    0x1011: ("motives", "hygiene"),
    0x1012: ("motives", "bladder"),
    0x1013: ("motives", "energy"),
    0x1014: ("motives", "fun"),
    0x1015: ("motives", "social_public"),
    0x1016: ("motives", "social_family"),
    0x1017: ("motives", "environment"),
    0x1018: ("motives", "mental"),
}

PET_OUTCOME_BCONS: dict[int, tuple] = {
    0x102C: ("chance_card", "outcomes", "a_good", "money"),
    0x102D: ("chance_card", "outcomes", "a_good", "job_level"),
    0x103A: ("chance_card", "chance_of_success_a"),
    0x1036: ("chance_card", "outcomes", "a_bad", "money"),
    0x1037: ("chance_card", "outcomes", "a_bad", "job_level"),
    0x1040: ("chance_card", "outcomes", "b_good", "money"),
    0x1041: ("chance_card", "outcomes", "b_good", "job_level"),
    0x104E: ("chance_card", "chance_of_success_b"),
    0x104A: ("chance_card", "outcomes", "b_bad", "money"),
    0x104B: ("chance_card", "outcomes", "b_bad", "job_level"),
}


def is_pet_spec(spec: dict) -> bool:
    return (spec.get("age_range") or "").lower() == "pet"


def bcon_maps(spec: dict) -> tuple[dict, dict]:
    if is_pet_spec(spec):
        return PET_LEVEL_FIELD_BCONS, PET_OUTCOME_BCONS
    return LEVEL_FIELD_BCONS, OUTCOME_BCONS


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", s)


def derive_internal_name(spec: dict) -> str:
    handle = spec.get("handle") or DEFAULT_HANDLE
    age_range = spec.get("age_range", "")
    return f"{slug(spec['name'])}-{age_range}Career-{handle}"


def resolve_guid(spec: dict) -> int:
    raw = spec.get("guid")
    if raw is not None:
        return int(raw, 16) if isinstance(raw, str) else int(raw)
    return pick(load_known_guids())


# Day-of-week bitmask: Mon=bit0 (value 1), Tue=bit1 (value 2), ..., Sun=bit6
# (value 64). Bit 7 (value 128) is unused. Confirmed against in-game observation:
# Athletic adult L1 mask=118 has Mon and Thu off; Paranormal L8 mask=29 is a
# Mon/Wed/Thu/Fri workweek; etc.
DAY_BIT = {"mon": 1, "tue": 2, "wed": 4, "thu": 8, "fri": 16, "sat": 32, "sun": 64}


def work_days_to_mask(days: list[str]) -> int:
    mask = 0
    for d in days:
        key = d.strip().lower()[:3]
        if key not in DAY_BIT:
            raise ValueError(f"unknown work day {d!r}; expected one of {list(DAY_BIT)}")
        mask |= DAY_BIT[key]
    return mask


def normalize_spec(spec: dict) -> dict:
    """Convert human-friendly fields to the integer form the BCON layer expects.

    - levels[].work_days (list of day names) → levels[].work_days_mask (bitmask)
    - levels[].skill_reqs values: visible levels (1–10) → internal (× 100)
    - levels[].chance_card.outcomes.*.skills values: same × 100 conversion
    """
    for lvl in spec.get("levels", []):
        if "work_days" in lvl:
            lvl["work_days_mask"] = work_days_to_mask(lvl["work_days"])
        if "skill_reqs" in lvl:
            lvl["skill_reqs"] = {k: int(v * 100) for k, v in lvl["skill_reqs"].items()}
        card = lvl.get("chance_card") or {}
        outcomes = card.get("outcomes") or {}
        for block in outcomes.values():
            if isinstance(block, dict) and "skills" in block:
                block["skills"] = {k: int(v * 100) for k, v in block["skills"].items()}
    return spec


def dig(d: dict, path: tuple, default=0):
    cur = d
    for key in path:
        if not isinstance(cur, dict):
            return default
        cur = cur.get(key)
        if cur is None:
            return default
    return cur


def encode_ctss(name: str, description: str) -> bytes:
    out = bytearray(64)
    out.extend(struct.pack("<HH", 0xFFFD, 2))
    placeholder = b"Sims2 - Needs Translation - batch1\x00"
    for s in (name, description):
        out.append(0x01)
        out.extend(s.encode("utf-8") + b"\x00")
        out.extend(placeholder)
    return bytes(out)


def encode_str_list(strings: list[str]) -> bytes:
    out = bytearray(64)
    out.extend(struct.pack("<HH", 0xFFFD, len(strings)))
    for s in strings:
        out.append(0x01)
        out.extend(s.encode("utf-8") + b"\x00")
        out.append(0x00)
    return bytes(out)


def encode_bcon_with_values(template_data: bytes, values: list[int]) -> bytes:
    # Layout: 64-byte name, uint8 count, uint8 flag, count × int16.
    out = bytearray(template_data[:64])
    out.append(len(values))
    out.append(template_data[65])  # preserve flag byte (typically 0x80 or 0x00)
    for v in values:
        out.extend(struct.pack("<h", v))
    return bytes(out)


def parse_bcon_values(data: bytes) -> list[int]:
    count = data[64]
    return list(struct.unpack_from(f"<{count}h", data, 66))


def guid_pair(guid: int) -> tuple[int, int]:
    """Split a 32-bit GUID into (lo, hi) signed int16 pair for BCON storage."""
    lo = guid & 0xFFFF
    hi = (guid >> 16) & 0xFFFF
    return (lo - 0x10000 if lo >= 0x8000 else lo,
            hi - 0x10000 if hi >= 0x8000 else hi)


def parse_guid_value(v) -> int | None:
    if v is None:
        return None
    if isinstance(v, str):
        return int(v, 16)
    return int(v)


def build_bcon_values(spec: dict, instance_id: int, template_values: list[int]) -> list[int]:
    # GUID BCONs (vehicle, outfit): 22 int16 = 11 32-bit GUIDs (slot 0..10 pairs).
    # Slot 0 (unemployed) is always zero — EA's convention.
    if instance_id in (BCON_VEHICLE_GUIDS, BCON_OUTFIT_GUIDS):
        field = "vehicle_guid" if instance_id == BCON_VEHICLE_GUIDS else "outfit_guid"
        values = list(template_values) if template_values else [0] * 22
        values[0] = values[1] = 0
        for i, lvl in enumerate(spec.get("levels", []), start=1):
            if 2 * i + 1 >= len(values):
                break
            guid = parse_guid_value(lvl.get(field))
            if guid is None:
                continue
            values[2 * i], values[2 * i + 1] = guid_pair(guid)
        return values

    if instance_id == BCON_TOP_MEMORY:
        raw = spec.get("career_top_memory_guid")
        if raw is None:
            return list(TOP_MEMORY_PLACEHOLDER)
        return list(guid_pair(parse_guid_value(raw)))

    if instance_id == BCON_LEVEL_COUNT:
        values = list(template_values) if template_values else [0] * 7
        values[0] = len(spec.get("levels", []))
        return values

    # Derive BCON 0x1057 (Chance Card Levels) from chance_card presence per level.
    if instance_id == BCON_CHANCE_CARD_LEVELS:
        n = len(template_values) or 11
        values = [0] * n
        for i, lvl in enumerate(spec.get("levels", []), start=1):
            if i >= n:
                break
            if lvl.get("chance_card"):
                values[i] = 1
        return values

    level_map, outcome_map = bcon_maps(spec)
    if instance_id in level_map:
        path = level_map[instance_id]
    elif instance_id in outcome_map:
        path = outcome_map[instance_id]
    else:
        return template_values

    n = len(template_values)
    values = [0] * n
    if template_values:
        values[0] = template_values[0]  # default: preserve template slot 0

    # Spec-provided motive baseline overrides slot 0 of motive BCONs.
    if instance_id in level_map and path[0] == "motives":
        baseline = spec.get("motives_baseline") or {}
        if path[1] in baseline:
            values[0] = int(baseline[path[1]])

    for i, lvl in enumerate(spec.get("levels", []), start=1):
        if i >= n:
            break
        values[i] = int(dig(lvl, path) or 0)
    return values


def build_objd(template_data: bytes, guid: int, internal_name: str) -> bytes:
    out = bytearray(template_data)
    # Read the template's name from its filename slot, before we overwrite it.
    old_name = bytes(template_data[:64]).rstrip(b"\x00")
    # 64-byte filename slot at offset 0
    name_bytes = internal_name.encode("ascii", errors="replace")
    out[:64] = name_bytes[:64].ljust(64, b"\x00")
    # GUID at offset 0x5C
    struct.pack_into("<I", out, 0x5C, guid)
    # Trailing name (Pascal-style: u16 length, u16 pad, bytes)
    idx = bytes(out).find(old_name, 64) if old_name else -1
    if idx < 0:
        return bytes(out)
    prefix = idx - 4  # length u16 + pad u16
    struct.pack_into("<H", out, prefix, len(name_bytes))
    # Truncate at end of new name, dropping old trailing bytes
    return bytes(out[:idx]) + name_bytes


def build_level_titles(spec: dict) -> bytes:
    """STR# 0x0093 layout:
        slot 0          'Unemployed'
        slots 1..2N     male (title, description) per level
        slots 2N+1..4N  female versions (fall back to male if spec omits *_female)
    """
    levels = spec.get("levels", [])
    strings = ["Unemployed"]
    for lvl in levels:
        strings.append(lvl.get("title", ""))
        strings.append(lvl.get("description", ""))
    for lvl in levels:
        strings.append(lvl.get("title_female") or lvl.get("title", ""))
        strings.append(lvl.get("description_female") or lvl.get("description", ""))
    return encode_str_list(strings)


JOB_SUMMARY_TEMPLATE = (
    "Sim: $Me\rCareer Track: $Object\rJob Title: $JobTitle:17\r"
    "Job Desc: $JobTitle:18\rLevel: $Local:1\rPerformance: $Local:2\r"
    "Cooking: $Local:3 For Promotion: $Local:4\r"
    "Mechanical: $Local:5  For Promotion: $Local:6\r"
    "Body: $Local:7  For Promotion: $Local:8\r"
    "Charisma: $Local:9  For Promotion: $Local:10\r"
    "Creativity: $Local:11 For Promotion: $Local:12\r"
    "Logic: $Local:13 For Promotion: $Local:14\r"
    "Friends: $Local:15 For Promotion: $Local:16\r"
    "Work Days: $Local:19\rStart Hour: $Local:20\rHours per Day: $Local:21"
)


def build_chance_cards(spec: dict) -> bytes:
    """Build STR# 0x012D from scratch — one card per level.

    Layout:
        slots 0-15  empty
        slot 16     job summary template (constant)
        slot 17     header (e.g. "$Me") — card 1 only
        slot 18     ignore_text ("Ignore") — universal dismiss text
        19, 20      card 1 choice_a, choice_b
        21..30      card 1 prompt + 4 outcomes (each duplicated for m/f)
        31+         subsequent cards, 12 slots each (same shape minus header/ignore)
    """
    levels = spec.get("levels", [])
    strings = [""] * 16
    strings.append(JOB_SUMMARY_TEMPLATE)
    strings.append(spec.get("header", "$Me"))
    strings.append(spec.get("ignore_text", "Ignore"))

    for lvl in levels:
        card = lvl.get("chance_card") or {}
        outcomes = card.get("outcomes") or {}
        strings.append(card.get("choice_a", ""))
        strings.append(card.get("choice_b", ""))
        prompt = card.get("prompt", "")
        strings.extend([prompt, prompt])
        for key in ("a_good", "a_bad", "b_good", "b_bad"):
            block = outcomes.get(key) or {}
            text = block.get("text", "") if isinstance(block, dict) else (block or "")
            strings.extend([text, text])

    return encode_str_list(strings)


def replace_resource(pkg: Package, type_id: int, instance_id: int, new_data: bytes) -> None:
    for r in pkg.resources:
        if r.type_id == type_id and r.instance_id == instance_id:
            r._raw = new_data
            r.compressed_length = 0
            return
    raise KeyError(f"resource type={type_id:#x} inst={instance_id:#x} not found")


def patch_career_reward(pkg: Package, spec: dict) -> None:
    """Overwrite the embedded reward object GUID in 'CT - Career Reward'.

    If the spec omits ``career_reward_guid``, the GUID is zeroed so the package
    doesn't ship the template's reward (which would be Law Enforcement's Justice
    Brick for adult careers or Pets Security's reward for pet careers).
    """
    new_guid = parse_guid_value(spec.get("career_reward_guid")) or 0
    for r in pkg.resources:
        if r.type_id != TYPE_BHAV or r.instance_id != BHAV_CAREER_REWARD_INST:
            continue
        data = r.data()
        name = bytes(data[:64]).rstrip(b"\x00").decode("ascii", errors="replace")
        if name != BHAV_CAREER_REWARD_NAME:
            continue
        if len(data) < CAREER_REWARD_GUID_OFFSET + 4:
            continue
        patched = bytearray(data)
        struct.pack_into("<I", patched, CAREER_REWARD_GUID_OFFSET, new_guid)
        r._raw = bytes(patched)
        r.compressed_length = 0
        return


def patch_upgrade_job(pkg: Package, spec: dict) -> None:
    """Overwrite the adult-career GUID in teen/elder's 'CT - Upgrade Job to Adult'.

    Without this, a teen Sim aging up would auto-transfer to whatever career
    the template was extracted from (Law Enforcement). If the spec omits
    ``upgrades_to_guid``, the GUID is zeroed and the teen has no upgrade target.
    """
    new_guid = parse_guid_value(spec.get("upgrades_to_guid")) or 0
    for r in pkg.resources:
        if r.type_id != TYPE_BHAV or r.instance_id != BHAV_UPGRADE_JOB_INST:
            continue
        data = r.data()
        name = bytes(data[:64]).rstrip(b"\x00").decode("ascii", errors="replace")
        if name != BHAV_UPGRADE_JOB_NAME:
            continue
        offset = upgrade_job_offset(data)
        if offset is None or len(data) < offset + 4:
            continue
        patched = bytearray(data)
        struct.pack_into("<I", patched, offset, new_guid)
        r._raw = bytes(patched)
        r.compressed_length = 0
        return


def overlay_icons(pkg: Package, career_dir: Path) -> None:
    """Replace (or add) PNG icons with <career_dir>/<role>.png if the file exists.

    Missing files fall through to the template's icon for that role. If the
    template doesn't carry an icon at this instance (e.g. Halloween has no
    instance 5), we add a new resource using the same group_id as the other
    icons.
    """
    existing_pngs = [r for r in pkg.resources if r.type_id == TYPE_PNG]
    icon_group_id = existing_pngs[0].group_id if existing_pngs else 0xFFFFFFFF

    for role, instance_id in ICON_INSTANCES.items():
        path = career_dir / f"{role}.png"
        if not path.exists():
            continue
        data = path.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"not a PNG: {path}")
        existing = next((r for r in pkg.resources
                         if r.type_id == TYPE_PNG and r.instance_id == instance_id), None)
        if existing:
            existing._raw = data
            existing.compressed_length = 0
        else:
            new_r = Resource(
                type_id=TYPE_PNG, group_id=icon_group_id,
                instance_id=instance_id, instance_hi=0,
                offset=0, length=len(data),
            )
            new_r._raw = data
            pkg.resources.append(new_r)


def build_career(spec: dict, template_path: Path, career_dir: Path) -> tuple[Package, str, int]:
    spec = normalize_spec(spec)
    pkg = read_package(template_path)

    internal_name = derive_internal_name(spec)
    guid = resolve_guid(spec)

    # The templates were extracted from EA careers, so every resource still
    # carries the EA career's group_id (e.g. teen_elder template → 0x7F3969B0
    # = Law Enforcement). Leaving it as-is causes the custom career's BCONs,
    # BHAVs, OBJD, etc. to collide with the EA original on (type, group,
    # instance) — the game's resource index then has overlapping entries from
    # two careers and reads from JobDataGlobals trip "Invalid constant".
    # Assigning the GUID as the new group_id gives every custom career its own
    # namespace.
    new_group = guid & 0xFFFFFFFF
    for r in pkg.resources:
        r.group_id = new_group

    replace_resource(pkg, TYPE_NREF, 0x41A7, internal_name.encode("ascii", errors="replace"))

    objd = next(r for r in pkg.resources if r.type_id == TYPE_OBJD)
    replace_resource(pkg, TYPE_OBJD, objd.instance_id, build_objd(objd.data(), guid, internal_name))

    # EA shipped "blank description" in CTSS for every career across all packs;
    # the player-facing intro is the level 1 description in STR# 0x0093. The
    # CTSS description slot exists but doesn't appear in any in-game surface
    # we've found, so we write the same placeholder EA uses.
    replace_resource(pkg, TYPE_CTSS, CTSS_INSTANCE, encode_ctss(spec["name"], "blank description"))

    replace_resource(pkg, TYPE_STR, STR_LEVEL_TITLES, build_level_titles(spec))

    replace_resource(pkg, TYPE_STR, STR_CHANCE_CARDS, build_chance_cards(spec))

    level_map, outcome_map = bcon_maps(spec)
    special_bcons = {BCON_VEHICLE_GUIDS, BCON_OUTFIT_GUIDS, BCON_CHANCE_CARD_LEVELS, BCON_TOP_MEMORY, BCON_LEVEL_COUNT}
    for r in pkg.resources:
        if r.type_id != TYPE_BCON:
            continue
        if (r.instance_id not in level_map and r.instance_id not in outcome_map
                and r.instance_id not in special_bcons):
            continue
        template = r.data()
        new_values = build_bcon_values(spec, r.instance_id, parse_bcon_values(template))
        r._raw = encode_bcon_with_values(template, new_values)
        r.compressed_length = 0

    patch_career_reward(pkg, spec)
    patch_upgrade_job(pkg, spec)

    overlay_icons(pkg, career_dir)

    return pkg, internal_name, guid


def main(argv: list[str]) -> int:
    positional = [a for a in argv[1:] if not a.startswith("--")]
    if not positional:
        print(f"Usage: {argv[0]} <career_dir> [<output.package>] [--template PATH]", file=sys.stderr)
        return 2

    career_dir = Path(positional[0]).resolve()
    if not career_dir.is_dir():
        print(f"error: not a directory: {career_dir}", file=sys.stderr)
        return 1

    spec_path = career_dir / "spec.json"
    if not spec_path.exists():
        print(f"error: spec.json not found in {career_dir}", file=sys.stderr)
        return 1

    out_path = Path(positional[1]) if len(positional) >= 2 else career_dir.parent / f"{career_dir.name}.package"

    with open(spec_path) as f:
        spec = json.load(f)

    if "--template" in argv:
        template_path = Path(argv[argv.index("--template") + 1])
    else:
        template_path = default_template_for(spec)

    pkg, internal_name, guid = build_career(spec, template_path, career_dir)
    write_package(pkg, out_path)
    print(f"Built {out_path}")
    print(f"  internal name: {internal_name}")
    print(f"  GUID: 0x{guid:08X}")
    print(f"  resources: {len(pkg.resources)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
