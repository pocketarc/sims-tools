# Authoring a Sims 2 career

This guide covers building a custom career for The Sims 2 using `sims2_make_career.py`. The output is a `.package` file you drop into the game's `Downloads` folder.

A career is a folder with one JSON spec and up to four PNG icons. The builder overlays the spec onto a baseline template (Halloween Store Clerk by default). Anything you don't override is inherited: the engine binding (`JobDataGlobals`), the work-uniform meshes, the carpool car, and the chance card pool when you don't supply one.

## Folder layout

```
my_career/
├── spec.json
├── medium.png      # 36x36, career detail icon
├── banner.png      # 120x27, wide banner shown atop the career panel
├── small_a.png     # 14x14, small icon variant
├── small_b.png     # 14x14, small icon variant
└── white.png       # 24x24, white silhouette of the career icon
```

PNGs are optional. Roles without a file fall through to the template's icon, so you can ship a 36x36 only and still get a coherent UI; the other slots will show Halloween's jack-o'-lantern. `white.png` isn't in the Halloween template; supply it and the builder adds it as a new resource (used by EA's adult-career UI for a monochrome label).

## Building

```bash
python3 sims2_make_career.py my_career
# -> my_career.package alongside the folder

python3 sims2_make_career.py my_career out/my_career.package
# -> explicit output path

python3 sims2_make_career.py my_career --template some_other_career.package
# -> override the auto-selected baseline
```

The template is picked from `data/templates/` based on `spec.age_range`:

| `age_range` | template | source |
|---|---|---|
| `Adult` | `adult.package` | EA's Law Enforcement adult |
| `TeenElder` (or anything else) | `teen_elder.package` | EA's Law Enforcement teen/elder |
| `Pet` | `pet.package` | EA's Pets Security |

Templates carry the correct BCON names per career type, which matters because the game reads BCONs by name. The Halloween mod is not a default template anymore (it had non-standard BCONs that don't match EA's wiring).

## Installing

Drop the `.package` into the game's user-content folder:

- **macOS**: `~/Documents/EA Games/The Sims 2 Legacy Collection/Downloads/`
- **Windows**: `Documents\EA Games\The Sims 2 Legacy Collection\Downloads\`

Restart the game. The career appears in the career chooser the next time a working-age Sim looks for a job. For the original (non-Legacy) Sims 2, the path is the same with `The Sims 2` instead of `The Sims 2 Legacy Collection`.

## spec.json reference

### Identity

```json
{
  "name": "Halloween Store Clerk",
  "age_range": "TeenElder",
  "handle": "PocketArC",
  "guid": "0x91A3A4E0"
}
```

- **`name`** (required): shown in the career chooser.
- **`age_range`** (required): `Adult`, `TeenElder`, `Pet`, or any other label. The game doesn't read this; it's baked into the mod's internal identifier as a human-readable hint. The shorter career ladder (3 levels in base game, 5 in some packs) is shared between teens and elders in Sims 2, so EA's "teen careers" are really teen/elder careers, hence the `TeenElder` convention.
- **`handle`** (optional, default `PocketArC`): your modder handle. Appended to the internal identifier.
- **`guid`** (optional): the career's 32-bit object identifier. Omit and the builder calls `sims2_pick_guid.pick()` to draw one that doesn't collide with any installed EA OBJD. Provide it (as `"0xDEADBEEF"` or an integer) only if you want a reproducible build.
- **`career_reward_guid`** (optional, adult/pet only): hex GUID of the buyable career reward object, the trophy or decoration Sims earn for topping the career. Inherits the template's reward (Law Enforcement's "Justice Brick" for adult, Pets Security's reward for pet) if not specified. Set to a real reward object's GUID, or omit and accept the inherited default.
- **`career_top_memory_guid`** (optional, adult/pet only): hex GUID of the memory token a Sim earns at the top of the career. Defaults to placeholder GUID `0x00010000` (a non-existent token) so a built career doesn't silently award the template's memory.
- **`upgrades_to_guid`** (optional, teen/elder only): hex GUID of the adult career a teen Sim auto-transfers into on aging up. Omit to have the teen land jobless on age-up.

The internal identifier is auto-generated as `<slug(name)>-<age_range>Career-<handle>` and written to both the OBJD and the NREF resource. For Halloween: `HalloweenStoreClerk-TeenElderCareer-PocketArC`.

The total level count is auto-derived from `len(levels)` and written into BCON `0x1019` slot 0; no need to set it explicitly.

### Levels

```json
"levels": [
  {
    "title": "Costume Sorter",
    "description": "You're unpacking boxes...",
    "pay": 50,
    "start_hour": 15,
    "hours_per_day": 3,
    "work_days": ["mon", "tue", "wed", "thu", "fri"],
    "family_friends": 0,
    "chance_card_frequency": 40,
    "pto": 15,
    "skill_reqs": { "logic": 1, "charisma": 1 },
    "motives": { "energy": -200 },
    "chance_card": {
      "choice_a": "Put it back in the box",
      "choice_b": "Sneak it into co-worker's lunch bag",
      "prompt": "You're digging through a stack of boxes...",
      "outcomes": {
        "a_good": { "text": "...", "money": 50, "skills": { "creativity": 1 } },
        "a_bad":  { "text": "...", "money": -25, "job_level": -1 },
        "b_good": { "text": "...", "skills": { "charisma": 1 } },
        "b_bad":  { "text": "...", "job_level": -1 }
      }
    }
  }
]
```

Per-level fields:

- **`title`**, **`description`**: shown in the career UI at this level. These are the male-pronoun variants; female Sims see them too unless `title_female` / `description_female` overrides are set.
- **`title_female`**, **`description_female`** (optional): female-pronoun variants of the above. STR# 0x0093 is laid out as `[Unemployed, male titles+descs per level, female titles+descs per level]`. The builder fills the female half from these fields when present and falls back to the male strings otherwise. EA usually shipped identical strings in both halves, but a handful of careers (Athletic teen L2, Criminal adult L1, Culinary adult, etc.) ship distinct gendered wording.
- **`pay`**: Simoleons per shift.
- **`start_hour`**: shift starts at this hour (0-23, 24-hour clock).
- **`hours_per_day`**: shift length.
- **`work_days`**: list of day names the Sim works. Accepted: `mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun` (case-insensitive; full names like `monday` also work, since only the first three letters are matched). Internally encoded as a 7-bit mask with Mon=1, Tue=2, Wed=4, Thu=8, Fri=16, Sat=32, Sun=64; bit 7 unused.
- **`family_friends`**: friend count required for promotion.
- **`chance_card_frequency`**: percent chance per shift of a chance card popping (0-100).
- **`pto`**: paid time off allowance.
- **`skill_reqs`**: promotion thresholds per skill. Skill names: `cooking`, `mechanical`, `body`, `charisma`, `creativity`, `logic`, `gardening`, `cleaning`. Values are visible skill levels (1 = one point, 2 = two points). Fractions work too: `logic: 1.5` is half-way to level 2.
- **`motives`**: per-shift motive cost layered on top of `motives_baseline` (see below). Same key set.
- **`vehicle_guid`** (optional): hex GUID (`"0x0C85AE14"`) of the carpool vehicle at this level. See the GUID reference at the bottom of this doc for known vehicles. Omit to inherit the template's value.
- **`outfit_guid`** (optional): hex GUID of the work uniform at this level. EA uses ~100 distinct outfits; pick by example from extracted careers.
- **`chance_card`**: the chance card that pops at this level. See below; omit if the level shouldn't trigger one. The builder writes BCON 0x1057 ("Chance Card Levels") to mark which levels have a card, derived from this field's presence.

Levels cap at 10. Adult careers use 10, teen/elder careers use 5 (sometimes 6, e.g. Criminal), pet careers use 4, mods like Halloween sometimes use 3 for a shorter teen/elder track.

### Chance cards

One card per level. The card at `levels[i].chance_card` triggers when a chance event fires while the Sim is at level `i+1`. The numeric outcomes are bundled with the text: `text` is the story shown after the player picks, and the other fields (`money`, `job_level`, `skills`) apply the numeric effect.

```json
"chance_card": {
  "choice_a": "Put it back in the box",
  "choice_b": "Sneak it into co-worker's lunch bag",
  "prompt": "You're digging through a stack of boxes...",
  "outcomes": {
    "a_good": { "text": "Manager finds it...",   "money":  50 },
    "a_bad":  { "text": "Co-worker panics...",   "money": -25 },
    "b_good": { "text": "Word spreads...",       "skills": { "charisma": 1 } },
    "b_bad":  { "text": "Blood-curdling scream", "job_level": -1 }
  }
}
```

Per-card fields:

- **`prompt`**: the scenario shown when the card pops.
- **`choice_a`** / **`choice_b`**: the two button labels.
- **`outcomes`**: four outcome blocks. Choice A resolves randomly to `a_good` or `a_bad`; same for B. Each block carries a `text` (shown after the resolution) plus any numeric effects:
  - **`money`**: Simoleon delta.
  - **`job_level`**: level change (`0` no change, `+1` promote, `-1` demote).
  - **`skills`**: per-skill deltas. Same keys as `skill_reqs`, values in visible levels (`1` = one full skill point, fractions allowed).

There's also a pair of top-level fields that apply across all cards:

- **`header`** (optional, default `"$Me"`): substitution-variable preamble used only by the first card. The game substitutes `$Me` with the Sim's name.
- **`ignore_text`** (optional, default `"Ignore"`): the label of the universal dismiss button shown on every chance card.

### Motives baseline

```json
"motives_baseline": {
  "hunger":        -125,
  "thirst":         -30,
  "comfort":       -250,
  "hygiene":        -75,
  "bladder":       -200,
  "energy":        -250,
  "fun":           -100,
  "social_public":  100,
  "social_family":  -75,
  "environment":      0,
  "mental":           0
}
```

The baseline is the per-shift motive cost that applies regardless of level. Per-level `motives` blocks stack on top.

If you omit `motives_baseline`, the template's values are kept. That currently means Halloween's. Set them explicitly when authoring a different career, or your Sims will mysteriously inherit Halloween's hunger profile.

Motive keys: `hunger`, `thirst`, `comfort`, `hygiene`, `bladder`, `energy`, `fun`, `social_public`, `social_family`, `environment`, `mental`.

## Common gotchas

- **GUID collisions**. If you set `guid` manually, check it against `data/known_guids.txt` (11,649 EA OBJDs). Easiest path is to omit it and let the builder pick. Random 32-bit collision probability against the EA set is about 1 in 369,000.
- **Levels cap at 10**. Anything beyond `levels[9]` is silently ignored.
- **Internal name length**. The auto-derived identifier sits inside the OBJD twice; longer names shrink the OBJD slightly (still valid, but uncommon territory). Test the built package by parsing it back: `python3 sims2_dbpf.py my_career.package`.
- **Gender-specific variants are flattened**. EA's chance cards carry two variants of each story (male-pronoun and female-pronoun) at consecutive STR# slots. The builder writes a single `prompt`/`text` per outcome to both slots. The game still works; you just lose the he/she split.
- **Empty `chance_card`**. A level with no `chance_card` block emits empty STR# slots for that card. The game has nothing to trigger at that level. Different from omitting `chance_cards` entirely; the layout is per-level now.

## Minimal example

The smallest spec.json that produces a working career:

```json
{
  "name": "Pumpkin Patch Hand",
  "age_range": "TeenElder",
  "levels": [
    {
      "title": "Field Picker",
      "description": "Pick pumpkins, get muddy.",
      "pay": 40,
      "start_hour": 15,
      "hours_per_day": 3,
      "work_days": ["mon", "tue", "wed", "thu", "fri"],
      "motives": { "energy": -150 }
    }
  ]
}
```

```bash
mkdir my_career
mv spec.json my_career/
python3 sims2_make_career.py my_career
```

GUID auto-picked, handle defaults to `PocketArC`. Template auto-selected by `age_range`: `Adult` -> Law Enforcement adult, `TeenElder` -> Law Enforcement teen/elder, `Pet` -> Pets Security. Anything the spec doesn't override (icons, motives baseline, opaque BCONs) inherits from the template. The level has no `chance_card` so the chance card slot is empty (no card triggers at this level). The career loads in-game; flesh it out when you're ready.

## Pet careers

Pet careers (Sims 2: Pets) use a different schema. Differences from adult and teen/elder:

- **No skills.** Pets don't have human skills, so `skill_reqs` and skill-delta outcomes don't apply. Replaced by:
  - **`needed_commands`** per level: how many pet commands (Speak, Come Here, etc.) the pet must learn before promotion.
  - **`pay_cat`** per level: separate wage table for cats (dogs use the regular `pay` field).
- **Chance card outcomes are money/job_level only**, no skill deltas in `outcomes.*`.
- **New `chance_of_success_a`/`chance_of_success_b`** fields in the chance card. These are per-level probabilities (0-100) that the picked choice resolves to the good outcome rather than the bad one. Adult careers don't have an explicit success probability; pets do.
- **4 levels typical**, not 10.

Pet careers also use different BCON semantics at some instance IDs (notably 0x103A and 0x104E, which encode `chance_of_success_a/b` for pets but skill outcomes for adults). The builder picks the right BCON map from `spec.age_range == "Pet"`.

**Building**: set `"age_range": "Pet"` in the spec. The builder auto-selects the pet template (`data/templates/pet.package`, derived from the Pets Security career).

## Reference: known vehicle GUIDs

Carpool vehicles used across EA careers, ranked by frequency:

| GUID | Uses | First seen | Notes |
|---|---:|---|---|
| `0x0C85AE14` | 184 | base_athletic L1 | Standard sedan; entry-level default |
| `0x8C5A4D9E` | 79 | base_business L3 | Mid-career sedan |
| `0x4CA1487C` | 40 | base_business L5 | Upgraded sedan |
| `0xCC69FDA3` | 16 | base_athletic L8 | Luxury sedan (senior levels) |
| `0x6CA4110A` | 16 | base_business L8 | Executive sedan |
| `0x6C6CDEC6` | 13 | base_athletic L10 | Limo / top-of-career |
| `0xCD08624E` | 8 | base_law_enforcement L3 | Police cruiser |
| `0xEC860630` | 8 | base_slacker L8 | Slacker / blue-collar |
| `0x4C413B80` | 7 | base_military L2 | Military jeep |
| `0x0CA42373` | 4 | base_athletic L4 | Sports car |
| `0x0D099B93` | 4 | base_business L10 | Business limo |
| `0x4D09B954` | 3 | base_medicine L1 | Medical vehicle |
| `0x4C03451A` | 3 | pets_security L2 | Pet career vehicle |
| `0xAD0AB49C` | 2 | base_law_enforcement L10 | Top law enforcement vehicle |
| `0xAC43E058` | 1 | base_military L10 | Military top-level vehicle |

Labels above are inferred from usage patterns. To confirm what a GUID actually renders as, peek inside an extracted career's source pack with SimPE.

## Reference: outfit GUIDs

~100 distinct outfit GUIDs are used across EA's 51 careers, often clustered by pack (Seasons careers share an outfit pool, FreeTime careers share another, etc.). Too many to enumerate inline. Pick by example: `rg outfit_guid data/extracted_careers/<career>/spec.json` for a career whose theme matches yours, then copy the GUID.

## Schools

Sims 2 ships two more "careers" for children: Private School (group `0x7F2DCBC6`, GUID `0xCC8F4C11`) and Public School (group `0x7F647BAD`, GUID `0xD06788B5`). Both are extracted as raw template packages at `data/templates/school_private.package` and `data/templates/school_public.package`, but the spec-driven builder doesn't support them yet. Schools use a different BCON schema:

- Wages -> **`Tuning - Billing`** (kids pay tuition; cashflow runs the opposite direction).
- Promotion -> **grade**, gated by `Mood Required for Grade` and the `Tuning - Chance - Grade` family of BCONs.
- One level only (the level title is "Private School Student" or "Public School Student"); grades are tracked via BCON outcomes, not separate STR# titles.
- No `Tuning - Daily Wages`, `Top Memory`, or carpool. Vehicle and outfit GUID BCONs exist but are empty.
- 46 BCONs total (vs 86 for adult careers), 7 BHAVs, plus TTAB/TTAs (interaction tables) that let the player sign their kid up.

To author a school mod, edit the template package directly with SimPE for now and pass it via `--template`. The builder will leave most BCONs untouched, which is what you want.

## What the spec still doesn't cover

- **Body model strings** (STR# 0x0130): referenced uniforms (`afBodyDeliveryPerson_Blue`, `afBodyCop_Uniform`). Identical across all careers; appears to be a template fallback.
- **SLOT resource** (instance 0x0080): 80 bytes of zeros. Empty placeholder.
- **EP-era opaque BCONs**:
  - `0x1056 Tuning - Flags` (3 values per career; meaning unclear)
  - `0x1059` (12 values, last consistently `-90`; meaning unclear)

If you need any of these, edit the template package directly with SimPE and pass it via `--template`.
