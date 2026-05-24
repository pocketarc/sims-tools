/* Inverse of buildCareer — walks a flat .package and reconstructs a CareerSpec
 * the form can edit. Port of sims2_extract_careers.py:build_spec et al.
 *
 * Doesn't handle QFS-compressed packages (readPackage throws on CompDIR). Pass
 * a package built by buildCareer or one round-tripped through
 * scripts/flatten-templates.py. */

import { parseBconValues } from "./bcon";
import {
    BCON_CHANCE_CARD_LEVELS,
    BCON_LEVEL_COUNT,
    BCON_OUTFIT_GUIDS,
    BCON_TOP_MEMORY,
    BCON_VEHICLE_GUIDS,
    BHAV_CAREER_REWARD_INST,
    BHAV_CAREER_REWARD_NAME,
    BHAV_UPGRADE_JOB_NAME,
    CAREER_REWARD_GUID_OFFSET,
    CTSS_INSTANCE,
    ICON_INSTANCES,
    LEVEL_FIELD_BCONS,
    OUTCOME_BCONS,
    PET_LEVEL_FIELD_BCONS,
    PET_OUTCOME_BCONS,
    type SpecPath,
    STR_CHANCE_CARDS,
    STR_LEVEL_TITLES,
    TOP_MEMORY_PLACEHOLDER,
    TYPE_BCON,
    TYPE_BHAV,
    TYPE_CTSS,
    TYPE_OBJD,
    TYPE_PNG,
    TYPE_STR,
    UPGRADE_JOB_GUID_OFFSET_BY_FORMAT,
} from "./constants";
import { type Package, type Resource, readPackage } from "./dbpf";
import type { AgeRange, CareerSpec, ChanceCard, ChanceCardOutcome, DayName, IconRole, Level, OutcomeKey } from "./spec";
import { ICON_ROLES } from "./spec";
import { englishStrings, parseCtss } from "./strings";

const BIT_TO_DAY: ReadonlyArray<[number, DayName]> = [
    [1, "mon"],
    [2, "tue"],
    [4, "wed"],
    [8, "thu"],
    [16, "fri"],
    [32, "sat"],
    [64, "sun"],
];

function maskToDays(mask: number): DayName[] {
    return BIT_TO_DAY.filter(([bit]) => (mask & bit) !== 0).map(([, name]) => name);
}

function ageRangeFor(nLevels: number): AgeRange {
    if (nLevels >= 10) {
        return "Adult";
    }
    if (nLevels === 4) {
        return "Pet";
    }
    return "TeenElder";
}

function formatGuidHex(g: number): string {
    return `0x${(g >>> 0).toString(16).toUpperCase().padStart(8, "0")}`;
}

function findRes(pkg: Package, typeId: number, instanceId?: number): Resource | undefined {
    for (const r of pkg.resources) {
        if (r.type_id !== typeId) {
            continue;
        }
        if (instanceId === undefined || r.instance_id === instanceId) {
            return r;
        }
    }
    return undefined;
}

function bconByInstance(pkg: Package): Map<number, Resource> {
    const m = new Map<number, Resource>();
    for (const r of pkg.resources) {
        if (r.type_id === TYPE_BCON) {
            m.set(r.instance_id, r);
        }
    }
    return m;
}

/* Walk a SpecPath into a Level object, creating intermediate dicts as needed,
   and set the leaf. Mirrors assign_nested in the Python extractor. */
function assignNested(target: Record<string, unknown>, path: SpecPath, value: unknown): void {
    let cur: Record<string, unknown> = target;
    for (let i = 0; i < path.length - 1; i += 1) {
        const key = path[i];
        if (key === undefined) {
            return;
        }
        const next = cur[key];
        if (next && typeof next === "object") {
            cur = next as Record<string, unknown>;
        } else {
            const fresh: Record<string, unknown> = {};
            cur[key] = fresh;
            cur = fresh;
        }
    }
    const last = path[path.length - 1];
    if (last !== undefined) {
        cur[last] = value;
    }
}

function normaliseSkills(obj: Record<string, number>): Record<string, number> {
    const out: Record<string, number> = {};
    for (const [k, v] of Object.entries(obj)) {
        const scaled = v / 100;
        out[k] = Number.isInteger(scaled) ? Math.trunc(scaled) : scaled;
    }
    return out;
}

const MOTIVE_BCONS: ReadonlyArray<[string, number]> = [
    ["hunger", 0x100e],
    ["thirst", 0x100f],
    ["comfort", 0x1010],
    ["hygiene", 0x1011],
    ["bladder", 0x1012],
    ["energy", 0x1013],
    ["fun", 0x1014],
    ["social_public", 0x1015],
    ["social_family", 0x1016],
    ["environment", 0x1017],
    ["mental", 0x1018],
];

function extractMotivesBaseline(bcons: Map<number, Resource>): Record<string, number> {
    const out: Record<string, number> = {};
    for (const [key, inst] of MOTIVE_BCONS) {
        const r = bcons.get(inst);
        if (!r) {
            continue;
        }
        const vals = parseBconValues(r.raw);
        const v = vals[0];
        if (v !== undefined) {
            out[key] = v;
        }
    }
    return out;
}

function extractLevelCount(bcons: Map<number, Resource>, fallback: number): number {
    const r = bcons.get(BCON_LEVEL_COUNT);
    if (!r) {
        return fallback;
    }
    const vals = parseBconValues(r.raw);
    const v = vals[0];
    return v && v > 0 ? v : fallback;
}

function extractCardText(strs: string[], i: number): Partial<ChanceCard> | null {
    let choiceA: string;
    let choiceB: string;
    let prompt: string;
    let aGood: string;
    let aBad: string;
    let bGood: string;
    let bBad: string;
    if (i === 0) {
        if (strs.length < 31) {
            return null;
        }
        choiceA = strs[19] ?? "";
        choiceB = strs[20] ?? "";
        prompt = strs[21] ?? "";
        aGood = strs[23] ?? "";
        aBad = strs[25] ?? "";
        bGood = strs[27] ?? "";
        bBad = strs[29] ?? "";
    } else {
        const base = 31 + (i - 1) * 12;
        if (base + 11 >= strs.length) {
            return null;
        }
        choiceA = strs[base] ?? "";
        choiceB = strs[base + 1] ?? "";
        prompt = strs[base + 2] ?? "";
        aGood = strs[base + 4] ?? "";
        aBad = strs[base + 6] ?? "";
        bGood = strs[base + 8] ?? "";
        bBad = strs[base + 10] ?? "";
    }
    if (!choiceA && !choiceB && !prompt) {
        return null;
    }
    const outcomes: Partial<Record<OutcomeKey, ChanceCardOutcome>> = {};
    if (aGood) {
        outcomes.a_good = { text: aGood };
    }
    if (aBad) {
        outcomes.a_bad = { text: aBad };
    }
    if (bGood) {
        outcomes.b_good = { text: bGood };
    }
    if (bBad) {
        outcomes.b_bad = { text: bBad };
    }
    const card: Partial<ChanceCard> = { choice_a: choiceA, choice_b: choiceB, prompt };
    if (Object.keys(outcomes).length > 0) {
        card.outcomes = outcomes;
    }
    return card;
}

function extractLevels(pkg: Package, nLevels: number, isPet: boolean): Level[] {
    const bcons = bconByInstance(pkg);
    const titlesRes = findRes(pkg, TYPE_STR, STR_LEVEL_TITLES);
    const titles = titlesRes ? englishStrings(parseCtss(titlesRes.raw)) : [];

    const levelMap = isPet ? PET_LEVEL_FIELD_BCONS : LEVEL_FIELD_BCONS;
    const outcomeMap = isPet ? PET_OUTCOME_BCONS : OUTCOME_BCONS;

    const femaleBase = 1 + 2 * nLevels;
    const levels: Level[] = [];

    for (let i = 0; i < nLevels; i += 1) {
        const maleTitleIdx = 1 + i * 2;
        const maleDescIdx = maleTitleIdx + 1;
        const femTitleIdx = femaleBase + i * 2;
        const femDescIdx = femTitleIdx + 1;
        const titleMale = titles[maleTitleIdx] ?? `Level ${i + 1}`;
        const descMale = titles[maleDescIdx] ?? "";
        const titleFemale = titles[femTitleIdx] ?? titleMale;
        const descFemale = titles[femDescIdx] ?? descMale;

        const lvl: Record<string, unknown> = { title: titleMale, description: descMale };
        if (titleFemale && titleFemale !== titleMale) {
            lvl.title_female = titleFemale;
        }
        if (descFemale && descFemale !== descMale) {
            lvl.description_female = descFemale;
        }

        // Per-level field BCONs (pay, hours, motives, skill_reqs, etc.)
        for (const [instStr, path] of Object.entries(levelMap)) {
            const inst = Number(instStr);
            const bcon = bcons.get(inst);
            if (!bcon) {
                continue;
            }
            const vals = parseBconValues(bcon.raw);
            const v = vals[i + 1];
            if (v === undefined) {
                continue;
            }
            // EA leaves slot 0 = template default and zeros unused level slots; drop zero leaves for sparse fields.
            const parent = path[0];
            if (v === 0 && (parent === "skill_reqs" || parent === "motives")) {
                continue;
            }
            assignNested(lvl, path, v);
        }

        // Chance-card outcome BCONs (per-level numeric overrides on top of the shared text).
        for (const [instStr, path] of Object.entries(outcomeMap)) {
            const inst = Number(instStr);
            const bcon = bcons.get(inst);
            if (!bcon) {
                continue;
            }
            const vals = parseBconValues(bcon.raw);
            const v = vals[i + 1];
            if (v === undefined || v === 0) {
                continue;
            }
            assignNested(lvl, path, v);
        }

        // Vehicle / outfit GUIDs (22 int16 = 11 32-bit pairs; slot 0 = unemployed).
        for (const [inst, field] of [
            [BCON_VEHICLE_GUIDS, "vehicle_guid"],
            [BCON_OUTFIT_GUIDS, "outfit_guid"],
        ] as const) {
            const bcon = bcons.get(inst);
            if (!bcon) {
                continue;
            }
            const vals = parseBconValues(bcon.raw);
            const loIdx = 2 * (i + 1);
            const hiIdx = loIdx + 1;
            if (hiIdx >= vals.length) {
                continue;
            }
            const lo = (vals[loIdx] ?? 0) & 0xffff;
            const hi = (vals[hiIdx] ?? 0) & 0xffff;
            const guid = ((hi << 16) | lo) >>> 0;
            if (guid !== 0) {
                lvl[field] = formatGuidHex(guid);
            }
        }

        // work_days_mask → work_days[]
        const mask = lvl.work_days_mask;
        if (typeof mask === "number") {
            lvl.work_days = maskToDays(mask);
            delete lvl.work_days_mask;
        }

        // skill_reqs and outcome skills: ÷100 to visible levels
        if (lvl.skill_reqs && typeof lvl.skill_reqs === "object") {
            lvl.skill_reqs = normaliseSkills(lvl.skill_reqs as Record<string, number>);
        }
        const card = lvl.chance_card as ChanceCard | undefined;
        if (card?.outcomes) {
            for (const block of Object.values(card.outcomes)) {
                if (block?.skills && typeof block.skills === "object") {
                    block.skills = normaliseSkills(block.skills as Record<string, number>);
                }
            }
        }

        levels.push(lvl as Level);
    }

    return levels;
}

function extractBhavGuids(pkg: Package): { career_reward?: number; upgrades_to?: number } {
    const out: { career_reward?: number; upgrades_to?: number } = {};
    for (const r of pkg.resources) {
        if (r.type_id !== TYPE_BHAV || r.instance_id !== BHAV_CAREER_REWARD_INST) {
            continue;
        }
        let nameEnd = 0;
        while (nameEnd < 64 && nameEnd < r.raw.length && r.raw[nameEnd] !== 0) {
            nameEnd += 1;
        }
        const name = new TextDecoder("ascii").decode(r.raw.subarray(0, nameEnd));
        const view = new DataView(r.raw.buffer, r.raw.byteOffset, r.raw.byteLength);
        if (name === BHAV_CAREER_REWARD_NAME && r.raw.length >= CAREER_REWARD_GUID_OFFSET + 4) {
            const reward = view.getUint32(CAREER_REWARD_GUID_OFFSET, true);
            if (reward !== 0) {
                out.career_reward = reward;
            }
        } else if (name === BHAV_UPGRADE_JOB_NAME && r.raw.length >= 66) {
            const format = view.getUint16(64, true);
            const offset = UPGRADE_JOB_GUID_OFFSET_BY_FORMAT[format];
            if (offset !== undefined && r.raw.length >= offset + 4) {
                const upgrade = view.getUint32(offset, true);
                if (upgrade !== 0) {
                    out.upgrades_to = upgrade;
                }
            }
        }
        break;
    }
    return out;
}

function extractTopMemory(bcons: Map<number, Resource>): number | undefined {
    const r = bcons.get(BCON_TOP_MEMORY);
    if (!r) {
        return undefined;
    }
    const vals = parseBconValues(r.raw);
    const lo = (vals[0] ?? 0) & 0xffff;
    const hi = (vals[1] ?? 0) & 0xffff;
    if (lo === TOP_MEMORY_PLACEHOLDER[0] && hi === TOP_MEMORY_PLACEHOLDER[1]) {
        return undefined;
    }
    const guid = ((hi << 16) | lo) >>> 0;
    return guid === 0 ? undefined : guid;
}

/* Derive the modder handle and age range from the internal name in the OBJD
   (format: "<slug>-<AgeRange>Career-<handle>"). Falls back to "EA" + the count-
   derived age range if the name doesn't parse. */
function parseInternalName(name: string, ageFromCount: AgeRange): { handle: string; age_range: AgeRange } {
    const m = name.match(/^(.*?)-(Adult|TeenElder|Pet)Career-(.+)$/);
    if (m) {
        return { handle: m[3] ?? "EA", age_range: m[2] as AgeRange };
    }
    return { handle: "EA", age_range: ageFromCount };
}

export interface ParsedPackage {
    spec: CareerSpec;
    /** PNG bytes per icon role, when the package carries them. */
    icons: Partial<Record<IconRole, Uint8Array>>;
}

export function parseCareerPackage(input: ArrayBuffer | Uint8Array): ParsedPackage {
    const pkg = readPackage(input);
    const bcons = bconByInstance(pkg);

    const objd = findRes(pkg, TYPE_OBJD);
    if (!objd) {
        throw new Error("Package has no OBJD — doesn't look like a career mod.");
    }
    const objdView = new DataView(objd.raw.buffer, objd.raw.byteOffset, objd.raw.byteLength);
    const guid = objdView.getUint32(0x5c, true);

    // OBJD's filename slot (offset 0, 64 bytes) holds the internal name.
    let nameEnd = 0;
    while (nameEnd < 64 && nameEnd < objd.raw.length && objd.raw[nameEnd] !== 0) {
        nameEnd += 1;
    }
    const internalName = new TextDecoder("ascii").decode(objd.raw.subarray(0, nameEnd));

    const ctss = findRes(pkg, TYPE_CTSS, CTSS_INSTANCE);
    const ctssStrings = ctss ? englishStrings(parseCtss(ctss.raw)) : [];
    const careerName = ctssStrings[0] ?? "";

    const titlesRes = findRes(pkg, TYPE_STR, STR_LEVEL_TITLES);
    const titleStrings = titlesRes ? englishStrings(parseCtss(titlesRes.raw)) : [];
    const fallbackCount = Math.max(1, Math.floor((titleStrings.length - 1) / 4));
    const nLevels = extractLevelCount(bcons, fallbackCount);

    const ageFromCount = ageRangeFor(nLevels);
    const { handle, age_range } = parseInternalName(internalName, ageFromCount);
    const isPet = age_range === "Pet";

    const levels = extractLevels(pkg, nLevels, isPet);

    // Merge chance-card text (STR# 0x012D) into per-level chance_card objects.
    const cardRes = findRes(pkg, TYPE_STR, STR_CHANCE_CARDS);
    const cardStrings = cardRes ? englishStrings(parseCtss(cardRes.raw)) : [];
    const cardPresence = bcons.get(BCON_CHANCE_CARD_LEVELS);
    const presenceVals = cardPresence ? parseBconValues(cardPresence.raw) : [];
    for (let i = 0; i < nLevels; i += 1) {
        if (presenceVals[i + 1] === 0) {
            continue;
        }
        const text = extractCardText(cardStrings, i);
        if (!text) {
            continue;
        }
        const level = levels[i];
        if (!level) {
            continue;
        }
        const existing: ChanceCard = level.chance_card ?? {};
        if (text.choice_a !== undefined) {
            existing.choice_a = text.choice_a;
        }
        if (text.choice_b !== undefined) {
            existing.choice_b = text.choice_b;
        }
        if (text.prompt !== undefined) {
            existing.prompt = text.prompt;
        }
        if (text.outcomes) {
            const merged: Partial<Record<OutcomeKey, ChanceCardOutcome>> = { ...(existing.outcomes ?? {}) };
            for (const [k, block] of Object.entries(text.outcomes) as [OutcomeKey, ChanceCardOutcome | undefined][]) {
                if (!block) {
                    continue;
                }
                merged[k] = { ...(merged[k] ?? {}), text: block.text };
            }
            existing.outcomes = merged;
        }
        level.chance_card = existing;
    }

    const spec: CareerSpec = {
        name: careerName,
        age_range,
        handle,
        guid: formatGuidHex(guid),
        motives_baseline: extractMotivesBaseline(bcons),
        levels,
    };

    // Top-level chance-card header / ignore-text overrides (only if non-default).
    const header = cardStrings[17];
    if (header && header !== "$Me") {
        spec.header = header;
    }
    const ignoreText = cardStrings[18];
    if (ignoreText && ignoreText !== "Ignore") {
        spec.ignore_text = ignoreText;
    }

    const bhavGuids = extractBhavGuids(pkg);
    if (bhavGuids.career_reward !== undefined) {
        spec.career_reward_guid = formatGuidHex(bhavGuids.career_reward);
    }
    if (bhavGuids.upgrades_to !== undefined) {
        spec.upgrades_to_guid = formatGuidHex(bhavGuids.upgrades_to);
    }
    const topMemory = extractTopMemory(bcons);
    if (topMemory !== undefined) {
        spec.career_top_memory_guid = formatGuidHex(topMemory);
    }

    const icons: Partial<Record<IconRole, Uint8Array>> = {};
    const roleByInstance: Record<number, IconRole> = {};
    for (const role of ICON_ROLES) {
        roleByInstance[ICON_INSTANCES[role]] = role;
    }
    for (const r of pkg.resources) {
        if (r.type_id !== TYPE_PNG) {
            continue;
        }
        const role = roleByInstance[r.instance_id];
        if (!role) {
            continue;
        }
        // Only accept actual PNGs — extracted EA careers may carry TGA bytes here.
        if (r.raw[0] === 0x89 && r.raw[1] === 0x50 && r.raw[2] === 0x4e && r.raw[3] === 0x47) {
            icons[role] = r.raw;
        }
    }

    return { spec, icons };
}
