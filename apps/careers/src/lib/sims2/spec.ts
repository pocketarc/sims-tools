export type AgeRange = "Adult" | "TeenElder" | "Pet";

export const SKILL_NAMES = [
    "cooking",
    "mechanical",
    "body",
    "charisma",
    "creativity",
    "logic",
    "gardening",
    "cleaning",
] as const;
export type SkillName = (typeof SKILL_NAMES)[number];

export const MOTIVE_KEYS = [
    "hunger",
    "thirst",
    "comfort",
    "hygiene",
    "bladder",
    "energy",
    "fun",
    "social_public",
    "social_family",
    "environment",
    "mental",
] as const;
export type MotiveKey = (typeof MOTIVE_KEYS)[number];

export const DAY_NAMES = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"] as const;
export type DayName = (typeof DAY_NAMES)[number];

export type Motives = Partial<Record<MotiveKey, number>>;
export type SkillReqs = Partial<Record<SkillName, number>>;

export type OutcomeKey = "a_good" | "a_bad" | "b_good" | "b_bad";

export interface ChanceCardOutcome {
    text?: string;
    money?: number;
    job_level?: number;
    skills?: SkillReqs;
}

export interface ChanceCard {
    prompt?: string;
    choice_a?: string;
    choice_b?: string;
    outcomes?: Partial<Record<OutcomeKey, ChanceCardOutcome>>;
    /** Pet variant only — probability (0-100) that choice A resolves to good. */
    chance_of_success_a?: number;
    /** Pet variant only — probability (0-100) that choice B resolves to good. */
    chance_of_success_b?: number;
}

export interface Level {
    title?: string;
    description?: string;
    /** Female-pronoun title variant. Falls back to `title` if absent. */
    title_female?: string;
    /** Female-pronoun description variant. Falls back to `description` if absent. */
    description_female?: string;
    pay?: number;
    start_hour?: number;
    hours_per_day?: number;
    work_days?: DayName[];
    /** Derived from work_days at normalize time. Don't set in the form. */
    work_days_mask?: number;
    family_friends?: number;
    chance_card_frequency?: number;
    pto?: number;
    life_score?: number;
    skill_reqs?: SkillReqs;
    motives?: Motives;
    /** Hex string like "0x0C85AE14" or numeric. Omit to inherit template. */
    vehicle_guid?: string | number;
    outfit_guid?: string | number;
    chance_card?: ChanceCard;
    /** Pet variant only — pet commands required for promotion. */
    needed_commands?: number;
    /** Pet variant only — separate wage table for cats. */
    pay_cat?: number;
}

export interface CareerSpec {
    name: string;
    /** Reference-only: EA's CTSS description slot is hardcoded to "blank description"
     *  in every shipped career; no in-game surface reads it. The builder writes the
     *  same placeholder, so this field is ignored at build time. Kept on the type for
     *  reading existing extracted spec.json files. */
    description?: string;
    age_range: AgeRange;
    handle?: string;
    /** Hex string like "0x91A3A4E0" or numeric. Omit to auto-pick a collision-free GUID. */
    guid?: string | number;
    header?: string;
    ignore_text?: string;
    motives_baseline?: Motives;
    /** Adult / Pet only — hex GUID of the buyable career reward object. If omitted,
     *  the embedded GUID is zeroed (no reward inherited from the template career). */
    career_reward_guid?: string | number;
    /** Adult / Pet only — hex GUID of the memory token earned at the top of the career.
     *  Defaults to a non-existent token (0x00010000) so the template's real memory
     *  isn't silently awarded. */
    career_top_memory_guid?: string | number;
    /** TeenElder only — hex GUID of the adult career a teen auto-transfers to on
     *  ageing up. Omit and the teen lands jobless. */
    upgrades_to_guid?: string | number;
    levels: Level[];
}

export type IconRole = "medium" | "banner" | "small_a" | "small_b" | "white";
export const ICON_ROLES: readonly IconRole[] = ["medium", "banner", "small_a", "small_b", "white"];
