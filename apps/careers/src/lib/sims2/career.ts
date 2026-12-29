/* buildCareer — port of sims2_make_career.py:build_career and helpers.
 *
 * Reads a flattened template package, overlays a spec onto it, replaces icons,
 * and returns the modified package bytes. Pure compute; safe to call from a
 * Web Worker.
 */

import { encodeBconWithValues, parseBconValues } from "./bcon";
import {
    BCON_CHANCE_CARD_LEVELS,
    BCON_LEVEL_COUNT,
    BCON_OUTFIT_GUIDS,
    BCON_TOP_MEMORY,
    BCON_VEHICLE_GUIDS,
    BHAV_CAREER_REWARD_INST,
    BHAV_CAREER_REWARD_NAME,
    BHAV_UPGRADE_JOB_INST,
    BHAV_UPGRADE_JOB_NAME,
    CAREER_REWARD_GUID_OFFSET,
    CTSS_INSTANCE,
    DAY_BIT,
    DEFAULT_HANDLE,
    ICON_INSTANCES,
    JOB_SUMMARY_TEMPLATE,
    LEVEL_FIELD_BCONS,
    NREF_INSTANCE,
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
    TYPE_NREF,
    TYPE_OBJD,
    TYPE_PNG,
    TYPE_STR,
    UPGRADE_JOB_GUID_OFFSET_BY_FORMAT,
} from "./constants";
import {
    findResource,
    indexOfBytes,
    type Package,
    readPackage,
    replaceResource,
    type Resource,
    writePackage,
} from "./dbpf";
import { parseGuid, pickGuid } from "./guid";
import type { CareerSpec, ChanceCardOutcome, IconRole, Level, OutcomeKey } from "./spec";
import { ICON_ROLES } from "./spec";
import { encodeCtss, encodeStrList } from "./strings";

const ASCII = new TextEncoder();

export interface BuildResult {
    /** The finished .package as bytes. */
    bytes: Uint8Array;
    /** Auto-derived internal name like "HalloweenStoreClerk-TeenElderCareer-PocketArC". */
    internalName: string;
    /** The 32-bit OBJD GUID actually used (auto-picked if spec.guid was empty). */
    guid: number;
}

export interface BuildInput {
    spec: CareerSpec;
    /** Bytes of the flattened template package matching spec.age_range. */
    template: ArrayBuffer | Uint8Array;
    /** Optional uploaded PNG bytes per role. Missing roles inherit the template's icon. */
    icons?: Partial<Record<IconRole, Uint8Array>>;
    /** Bundled set of EA GUIDs to avoid when auto-picking. */
    knownGuids: Set<number>;
}

export function buildCareer(input: BuildInput): BuildResult {
    const spec = normalizeSpec(input.spec);
    const pkg = readPackage(input.template);

    const internalName = deriveInternalName(spec);
    const guid = resolveGuid(spec, input.knownGuids);

    // Re-namespace every resource by setting group_id to the new career's GUID.
    // The templates were extracted from EA careers, so they still carry the EA
    // career's group_id (e.g. teen_elder template → 0x7F3969B0 = Law Enforcement).
    // Leaving it as-is would cause the custom career's BCONs/BHAVs/OBJD to collide
    // with the EA original on (type, group, instance); the game's resource index
    // would then have overlapping entries from two careers, and JobDataGlobals
    // reads trip "Invalid constant".
    const newGroup = guid >>> 0;
    for (const r of pkg.resources) {
        r.group_id = newGroup;
    }

    replaceResource(pkg, TYPE_NREF, NREF_INSTANCE, ASCII.encode(internalName));

    const objd = findResource(pkg, TYPE_OBJD);
    if (!objd) {
        throw new Error("Template has no OBJD resource");
    }
    replaceResource(pkg, TYPE_OBJD, objd.instance_id, buildObjd(objd.raw, guid, internalName));

    // EA shipped "blank description" in CTSS for every career across all packs;
    // the player-facing intro is the level 1 description in STR# 0x0093. The
    // CTSS description slot exists but doesn't appear in any in-game surface
    // we've found, so we write the same placeholder EA uses.
    replaceResource(pkg, TYPE_CTSS, CTSS_INSTANCE, encodeCtss(spec.name, "blank description"));
    replaceResource(pkg, TYPE_STR, STR_LEVEL_TITLES, buildLevelTitles(spec));
    replaceResource(pkg, TYPE_STR, STR_CHANCE_CARDS, buildChanceCards(spec));

    const isPet = spec.age_range === "Pet";
    const levelMap = isPet ? PET_LEVEL_FIELD_BCONS : LEVEL_FIELD_BCONS;
    const outcomeMap = isPet ? PET_OUTCOME_BCONS : OUTCOME_BCONS;
    const specialBcons = new Set([
        BCON_VEHICLE_GUIDS,
        BCON_OUTFIT_GUIDS,
        BCON_CHANCE_CARD_LEVELS,
        BCON_TOP_MEMORY,
        BCON_LEVEL_COUNT,
    ]);

    for (const r of pkg.resources) {
        if (r.type_id !== TYPE_BCON) {
            continue;
        }
        const mapped = r.instance_id in levelMap || r.instance_id in outcomeMap || specialBcons.has(r.instance_id);
        if (!mapped) {
            continue;
        }
        const templateValues = parseBconValues(r.raw);
        const newValues = buildBconValues(spec, r.instance_id, templateValues, levelMap, outcomeMap);
        r.raw = encodeBconWithValues(r.raw, newValues);
    }

    patchCareerReward(pkg, spec);
    patchUpgradeJob(pkg, spec);

    overlayIcons(pkg, input.icons ?? {});

    return { bytes: writePackage(pkg), internalName, guid };
}

/* ---------- Helpers ---------- */

function slug(s: string): string {
    return s.replace(/[^A-Za-z0-9]/g, "");
}

export function deriveInternalName(spec: CareerSpec): string {
    const handle = spec.handle && spec.handle.length > 0 ? spec.handle : DEFAULT_HANDLE;
    return `${slug(spec.name)}-${spec.age_range}Career-${handle}`;
}

function resolveGuid(spec: CareerSpec, known: Set<number>): number {
    const explicit = parseGuid(spec.guid);
    if (explicit !== undefined) {
        return explicit;
    }
    return pickGuid(known);
}

export function workDaysToMask(days: readonly string[]): number {
    let mask = 0;
    for (const d of days) {
        const key = d.trim().toLowerCase().slice(0, 3);
        const bit = DAY_BIT[key];
        if (bit === undefined) {
            throw new Error(`Unknown work day ${JSON.stringify(d)} (expected sun/mon/tue/wed/thu/fri/sat)`);
        }
        mask |= bit;
    }
    return mask;
}

function mapValues<K extends string>(
    obj: Partial<Record<K, number>>,
    fn: (v: number) => number,
): Partial<Record<K, number>> {
    const out: Partial<Record<K, number>> = {};
    for (const [k, v] of Object.entries(obj) as [K, number | undefined][]) {
        if (v !== undefined) {
            out[k] = fn(v);
        }
    }
    return out;
}

/* Convert form-friendly values (visible skill levels, day names) to the integer
   form the BCON layer wants. Returns a new spec — never mutates the input. */
export function normalizeSpec(spec: CareerSpec): CareerSpec {
    const levels: Level[] = spec.levels.map((lvl) => {
        const next: Level = { ...lvl };
        if (lvl.work_days && lvl.work_days.length > 0) {
            next.work_days_mask = workDaysToMask(lvl.work_days);
        }
        if (lvl.skill_reqs) {
            next.skill_reqs = mapValues(lvl.skill_reqs, (v) => Math.trunc(v * 100));
        }
        if (lvl.chance_card) {
            const oldOutcomes = lvl.chance_card.outcomes ?? {};
            const newOutcomes: Partial<Record<OutcomeKey, ChanceCardOutcome>> = {};
            for (const [k, block] of Object.entries(oldOutcomes) as [OutcomeKey, ChanceCardOutcome | undefined][]) {
                if (!block) {
                    continue;
                }
                if (block.skills) {
                    newOutcomes[k] = { ...block, skills: mapValues(block.skills, (v) => Math.trunc(v * 100)) };
                } else {
                    newOutcomes[k] = block;
                }
            }
            next.chance_card = { ...lvl.chance_card, outcomes: newOutcomes };
        }
        return next;
    });
    return { ...spec, levels };
}

/* Walk a dotted path through a nested object, returning the numeric leaf or
   `fallback` if any step is missing. */
function dig(root: unknown, path: SpecPath, fallback = 0): number {
    let cur: unknown = root;
    for (const key of path) {
        if (cur === null || cur === undefined || typeof cur !== "object") {
            return fallback;
        }
        cur = (cur as Record<string, unknown>)[key];
        if (cur === null || cur === undefined) {
            return fallback;
        }
    }
    if (typeof cur === "number") {
        return cur;
    }
    return fallback;
}

/* Split a uint32 GUID into the (lo, hi) signed int16 pair the BCON expects. */
function guidPair(guid: number): [number, number] {
    const lo = guid & 0xffff;
    const hi = (guid >>> 16) & 0xffff;
    return [lo >= 0x8000 ? lo - 0x10000 : lo, hi >= 0x8000 ? hi - 0x10000 : hi];
}

function buildBconValues(
    spec: CareerSpec,
    instanceId: number,
    templateValues: number[],
    levelMap: Readonly<Record<number, SpecPath>>,
    outcomeMap: Readonly<Record<number, SpecPath>>,
): number[] {
    // Vehicle / outfit GUID BCONs: 22 int16 = 11 32-bit GUIDs.
    if (instanceId === BCON_VEHICLE_GUIDS || instanceId === BCON_OUTFIT_GUIDS) {
        const field = instanceId === BCON_VEHICLE_GUIDS ? "vehicle_guid" : "outfit_guid";
        const values = templateValues.length > 0 ? templateValues.slice() : new Array<number>(22).fill(0);
        // Slot 0 (unemployed) and slot 1 reserved.
        values[0] = 0;
        values[1] = 0;
        for (let i = 0; i < spec.levels.length; i += 1) {
            const slot = i + 1;
            if (2 * slot + 1 >= values.length) {
                break;
            }
            const lvl = spec.levels[i];
            if (!lvl) {
                continue;
            }
            const raw = lvl[field as keyof Level] as string | number | undefined;
            const g = parseGuid(raw);
            if (g === undefined) {
                continue;
            }
            const [lo, hi] = guidPair(g);
            values[2 * slot] = lo;
            values[2 * slot + 1] = hi;
        }
        return values;
    }

    // Top Memory (BCON 0x1058) — 2 int16 = the 32-bit GUID of the memory token
    // awarded at the top of the career. Falls back to a placeholder GUID
    // (0x00010000) for a non-existent token so the template's real memory isn't
    // silently inherited.
    if (instanceId === BCON_TOP_MEMORY) {
        const raw = spec.career_top_memory_guid;
        const g = parseGuid(raw);
        if (g === undefined) {
            return TOP_MEMORY_PLACEHOLDER.slice();
        }
        const [lo, hi] = guidPair(g);
        return [lo, hi];
    }

    // Tuning (BCON 0x1019) — slot 0 = total career level count, derived from
    // levels.length. Remaining slots are opaque tuning values we preserve.
    if (instanceId === BCON_LEVEL_COUNT) {
        const values = templateValues.length > 0 ? templateValues.slice() : new Array<number>(7).fill(0);
        values[0] = spec.levels.length;
        return values;
    }

    // Chance card presence flags (BCON 0x1057).
    if (instanceId === BCON_CHANCE_CARD_LEVELS) {
        const n = templateValues.length > 0 ? templateValues.length : 11;
        const values = new Array<number>(n).fill(0);
        for (let i = 0; i < spec.levels.length; i += 1) {
            const slot = i + 1;
            if (slot >= n) {
                break;
            }
            const lvl = spec.levels[i];
            if (lvl?.chance_card) {
                values[slot] = 1;
            }
        }
        return values;
    }

    const path = levelMap[instanceId] ?? outcomeMap[instanceId];
    if (!path) {
        return templateValues;
    }

    const n = templateValues.length;
    const values = new Array<number>(n).fill(0);
    if (templateValues.length > 0 && templateValues[0] !== undefined) {
        values[0] = templateValues[0];
    }

    // Spec-supplied motive baseline overrides slot 0 for motive BCONs.
    if (instanceId in levelMap && path[0] === "motives" && path[1] !== undefined) {
        const baseline = spec.motives_baseline;
        const motiveKey = path[1];
        if (baseline && motiveKey in baseline) {
            const v = (baseline as Record<string, number | undefined>)[motiveKey];
            if (typeof v === "number") {
                values[0] = Math.trunc(v);
            }
        }
    }

    for (let i = 0; i < spec.levels.length; i += 1) {
        const slot = i + 1;
        if (slot >= n) {
            break;
        }
        const lvl = spec.levels[i];
        if (!lvl) {
            continue;
        }
        values[slot] = Math.trunc(dig(lvl, path, 0));
    }
    return values;
}

function buildObjd(template: Uint8Array, guid: number, internalName: string): Uint8Array {
    // Template's name lives in the 64-byte filename slot at offset 0, and again
    // later in the OBJD body as a Pascal-style string with a u16 length prefix.
    const oldNameSlot = template.subarray(0, 64);
    let oldNameLen = 0;
    while (oldNameLen < 64 && oldNameSlot[oldNameLen] !== 0) {
        oldNameLen += 1;
    }
    const oldName = oldNameSlot.slice(0, oldNameLen);

    const newName = ASCII.encode(internalName);
    const out = new Uint8Array(template.length);
    out.set(template, 0);

    // Filename slot: overwrite, pad with zeros.
    const slot = out.subarray(0, 64);
    slot.fill(0);
    slot.set(newName.subarray(0, Math.min(newName.length, 64)));

    // GUID at offset 0x5C.
    const view = new DataView(out.buffer, out.byteOffset, out.byteLength);
    view.setUint32(0x5c, guid >>> 0, true);

    // Find the trailing copy of the old name (after offset 64).
    const idx = oldName.length > 0 ? indexOfBytes(out, oldName, 64) : -1;
    if (idx < 0) {
        return out;
    }
    const lenPrefixOffset = idx - 4; // u16 length + u16 pad
    if (lenPrefixOffset < 0) {
        return out;
    }
    view.setUint16(lenPrefixOffset, newName.length, true);

    // Truncate body at end of new name; drop any old trailing bytes.
    const head = out.slice(0, idx);
    const result = new Uint8Array(head.length + newName.length);
    result.set(head, 0);
    result.set(newName, head.length);
    return result;
}

/* STR# 0x0093 layout:
 *   slot 0          'Unemployed'
 *   slots 1..2N     male (title, description) per level
 *   slots 2N+1..4N  female versions (fall back to male if spec omits *_female)
 */
function buildLevelTitles(spec: CareerSpec): Uint8Array {
    const strings: string[] = ["Unemployed"];
    for (const lvl of spec.levels) {
        strings.push(lvl.title ?? "");
        strings.push(lvl.description ?? "");
    }
    for (const lvl of spec.levels) {
        strings.push(lvl.title_female ?? lvl.title ?? "");
        strings.push(lvl.description_female ?? lvl.description ?? "");
    }
    return encodeStrList(strings);
}

/* STR# 0x012D layout (verified empirically in EA careers):
 *   slots 0..15  empty
 *   slot 16      JOB_SUMMARY_TEMPLATE
 *   slot 17      header ("$Me") — only card 1 uses it
 *   slot 18      ignore_text ("Ignore")
 *   per card (12 slots): choice_a, choice_b, prompt×2, a_good×2, a_bad×2, b_good×2, b_bad×2
 *
 * Gender-specific variants (male/female pronoun split) are flattened — we write
 * the same string into both consecutive slots.
 */
function buildChanceCards(spec: CareerSpec): Uint8Array {
    const strings: string[] = new Array<string>(16).fill("");
    strings.push(JOB_SUMMARY_TEMPLATE);
    strings.push(spec.header ?? "$Me");
    strings.push(spec.ignore_text ?? "Ignore");

    for (const lvl of spec.levels) {
        const card = lvl.chance_card ?? {};
        const outcomes = card.outcomes ?? {};
        strings.push(card.choice_a ?? "");
        strings.push(card.choice_b ?? "");
        const prompt = card.prompt ?? "";
        strings.push(prompt, prompt);
        for (const key of ["a_good", "a_bad", "b_good", "b_bad"] as const) {
            const block = outcomes[key];
            const text = block?.text ?? "";
            strings.push(text, text);
        }
    }

    return encodeStrList(strings);
}

const PNG_MAGIC = new Uint8Array([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function isPng(data: Uint8Array): boolean {
    if (data.length < PNG_MAGIC.length) {
        return false;
    }
    for (let i = 0; i < PNG_MAGIC.length; i += 1) {
        if (data[i] !== PNG_MAGIC[i]) {
            return false;
        }
    }
    return true;
}

/* Overwrite the embedded reward-object GUID in the 'CT - Career Reward' BHAV.
   If the spec omits career_reward_guid, the GUID is zeroed so the package
   doesn't ship the template's reward (Law Enforcement's Justice Brick for
   adult, Pets Security's reward for pet). Teen/elder templates don't carry
   this BHAV at all; the function is a silent no-op there. */
function patchCareerReward(pkg: Package, spec: CareerSpec): void {
    const newGuid = parseGuid(spec.career_reward_guid) ?? 0;
    for (const r of pkg.resources) {
        if (r.type_id !== TYPE_BHAV || r.instance_id !== BHAV_CAREER_REWARD_INST) {
            continue;
        }
        const name = readPascalishName(r.raw);
        if (name !== BHAV_CAREER_REWARD_NAME) {
            continue;
        }
        if (r.raw.length < CAREER_REWARD_GUID_OFFSET + 4) {
            continue;
        }
        const view = new DataView(r.raw.buffer, r.raw.byteOffset, r.raw.byteLength);
        view.setUint32(CAREER_REWARD_GUID_OFFSET, newGuid >>> 0, true);
        return;
    }
}

/* Overwrite the adult-career GUID in teen/elder's 'CT - Upgrade Job to Adult'
   BHAV. Without this, a teen aging up would auto-transfer to whatever career
   the template was extracted from (Law Enforcement). If the spec omits
   upgrades_to_guid, the GUID is zeroed and the teen lands jobless on age-up.

   The literal offset depends on BHAV format: 0x8007 (Base) uses 0x06A; 0x8009
   (EP5+) uses 0x06B because the newer format inserts one extra byte before the
   literal. Adult/pet templates don't carry this BHAV; silent no-op. */
function patchUpgradeJob(pkg: Package, spec: CareerSpec): void {
    const newGuid = parseGuid(spec.upgrades_to_guid) ?? 0;
    for (const r of pkg.resources) {
        if (r.type_id !== TYPE_BHAV || r.instance_id !== BHAV_UPGRADE_JOB_INST) {
            continue;
        }
        const name = readPascalishName(r.raw);
        if (name !== BHAV_UPGRADE_JOB_NAME) {
            continue;
        }
        if (r.raw.length < 66) {
            continue;
        }
        const view = new DataView(r.raw.buffer, r.raw.byteOffset, r.raw.byteLength);
        const format = view.getUint16(64, true);
        const offset = UPGRADE_JOB_GUID_OFFSET_BY_FORMAT[format];
        if (offset === undefined || r.raw.length < offset + 4) {
            continue;
        }
        view.setUint32(offset, newGuid >>> 0, true);
        return;
    }
}

/* Read a null-padded ASCII name from the first 64 bytes of a resource. */
function readPascalishName(raw: Uint8Array): string {
    let end = 0;
    while (end < 64 && end < raw.length && raw[end] !== 0) {
        end += 1;
    }
    return new TextDecoder("ascii").decode(raw.subarray(0, end));
}

function overlayIcons(pkg: Package, icons: Partial<Record<IconRole, Uint8Array>>): void {
    const existingPng = pkg.resources.find((r) => r.type_id === TYPE_PNG);
    const iconGroupId = existingPng ? existingPng.group_id : 0xffffffff;

    for (const role of ICON_ROLES) {
        const data = icons[role];
        if (!data || data.length === 0) {
            continue;
        }
        if (!isPng(data)) {
            throw new Error(`Icon "${role}" is not a PNG (magic bytes mismatch)`);
        }
        const instanceId = ICON_INSTANCES[role];
        const existing = pkg.resources.find((r) => r.type_id === TYPE_PNG && r.instance_id === instanceId);
        if (existing) {
            existing.raw = data;
        } else {
            const newR: Resource = {
                type_id: TYPE_PNG,
                group_id: iconGroupId,
                instance_id: instanceId,
                instance_hi: 0,
                raw: data,
            };
            pkg.resources.push(newR);
        }
    }
}
