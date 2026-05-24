/* DBPF resource FourCC type IDs (little-endian on disk, written as big-endian ints here). */
export const TYPE_OBJD = 0x4f424a44;
export const TYPE_CTSS = 0x43545353;
export const TYPE_STR = 0x53545223;
export const TYPE_MMAT = 0x4dab4e9e;
export const TYPE_GZPS = 0xebcf3e27;
export const TYPE_COMPDIR = 0xe86b1eef;
export const TYPE_BCON = 0x42434f4e;
export const TYPE_BHAV = 0x42484156;
export const TYPE_NREF = 0x4e524546;
export const TYPE_PNG = 0x856ddbac;

/* Special instance IDs the career template uses. */
export const CTSS_INSTANCE = 0x07d0;
export const NREF_INSTANCE = 0x41a7;
export const STR_LEVEL_TITLES = 0x0093;
export const STR_CHANCE_CARDS = 0x012d;

/* BCONs whose 22 int16 values pack 11 32-bit GUIDs (slot 0 = unemployed). */
export const BCON_VEHICLE_GUIDS = 0x100c;
export const BCON_OUTFIT_GUIDS = 0x1055;
/* BCON 0x1057 is a per-level boolean: does this level have a chance card? */
export const BCON_CHANCE_CARD_LEVELS = 0x1057;
/* BCON 0x1058 (Top Memory) — 2 int16 = 32-bit GUID of the memory token a Sim
   earns at the top of the career. Defaults to placeholder GUID 0x00010000 (a
   non-existent token) so a built career doesn't silently award the template
   career's real memory. */
export const BCON_TOP_MEMORY = 0x1058;
export const TOP_MEMORY_PLACEHOLDER: readonly number[] = [0, 1];
/* BCON 0x1019 ("Tuning") slot 0 = total career level count. Read by the
   CT - Career Reward BHAV to gate reward unlock; auto-derived from levels.length. */
export const BCON_LEVEL_COUNT = 0x1019;

/* Career reward BHAV — instance 0x1001 in adult and pet templates only.
   Teen/elder doesn't carry one (EA teen/elder careers don't give rewards).
   The 4-byte reward object GUID is embedded as a literal at body offset 0x086. */
export const BHAV_CAREER_REWARD_INST = 0x1001;
export const BHAV_CAREER_REWARD_NAME = "CT - Career Reward";
export const CAREER_REWARD_GUID_OFFSET = 0x086;

/* Upgrade-job BHAV — instance 0x1001 in teen/elder templates only (replaces
   the Career Reward slot at the same instance ID). When a teen ages up, the
   game auto-transfers them to the adult career identified here.
   The GUID literal offset depends on BHAV format: 0x8007 (Base) uses 0x06A,
   0x8009 (EP5+) uses 0x06B because the newer format inserts one extra byte
   before the literal. */
export const BHAV_UPGRADE_JOB_INST = 0x1001;
export const BHAV_UPGRADE_JOB_NAME = "CT - Upgrade Job to Adult";
export const UPGRADE_JOB_GUID_OFFSET_BY_FORMAT: Record<number, number> = {
    32775: 0x06a,
    32777: 0x06b,
};

import type { IconRole } from "./spec";

export const ICON_INSTANCES: Record<IconRole, number> = {
    medium: 1,
    banner: 2,
    small_a: 3,
    small_b: 4,
    white: 5,
};

/* Day-of-week bitmask. Mon=bit 0 (value 1), Tue=bit 1 (value 2), …, Sun=bit 6
   (value 64). Bit 7 (value 128) is unused. Confirmed against in-game observation:
   Athletic adult L1 mask=118 = Tue|Wed|Fri|Sat|Sun (Mon and Thu off);
   Paranormal L8 mask=29 = Mon|Wed|Thu|Fri. */
export const DAY_BIT: Record<string, number> = {
    mon: 1,
    tue: 2,
    wed: 4,
    thu: 8,
    fri: 16,
    sat: 32,
    sun: 64,
};

/* Path into the spec used by build_bcon_values to locate per-level values.
   Empty-string entries are not used (see Python's tuple form). */
export type SpecPath = readonly string[];

/* Adult / teen-elder career: per-level field BCONs.
   Each BCON instance maps to a path inside `levels[i]`. */
export const LEVEL_FIELD_BCONS: Readonly<Record<number, SpecPath>> = {
    4096: ["pay"],
    4097: ["start_hour"],
    4098: ["hours_per_day"],
    4099: ["family_friends"],
    4122: ["work_days_mask"],
    4123: ["chance_card_frequency"],
    4180: ["pto"],
    4109: ["life_score"],
    4100: ["skill_reqs", "cooking"],
    4101: ["skill_reqs", "mechanical"],
    4102: ["skill_reqs", "body"],
    4103: ["skill_reqs", "charisma"],
    4104: ["skill_reqs", "creativity"],
    4105: ["skill_reqs", "logic"],
    4106: ["skill_reqs", "gardening"],
    4107: ["skill_reqs", "cleaning"],
    4110: ["motives", "hunger"],
    4111: ["motives", "thirst"],
    4112: ["motives", "comfort"],
    4113: ["motives", "hygiene"],
    4114: ["motives", "bladder"],
    4115: ["motives", "energy"],
    4116: ["motives", "fun"],
    4117: ["motives", "social_public"],
    4118: ["motives", "social_family"],
    4119: ["motives", "environment"],
    4120: ["motives", "mental"],
};

/* Adult / teen-elder career: chance-card outcome numeric BCONs. */
export const OUTCOME_BCONS: Readonly<Record<number, SpecPath>> = {
    4140: ["chance_card", "outcomes", "a_good", "money"],
    4141: ["chance_card", "outcomes", "a_good", "job_level"],
    4142: ["chance_card", "outcomes", "a_good", "skills", "cooking"],
    4143: ["chance_card", "outcomes", "a_good", "skills", "mechanical"],
    4144: ["chance_card", "outcomes", "a_good", "skills", "body"],
    4145: ["chance_card", "outcomes", "a_good", "skills", "charisma"],
    4146: ["chance_card", "outcomes", "a_good", "skills", "creativity"],
    4147: ["chance_card", "outcomes", "a_good", "skills", "logic"],
    4148: ["chance_card", "outcomes", "a_good", "skills", "gardening"],
    4149: ["chance_card", "outcomes", "a_good", "skills", "cleaning"],
    4150: ["chance_card", "outcomes", "a_bad", "money"],
    4151: ["chance_card", "outcomes", "a_bad", "job_level"],
    4152: ["chance_card", "outcomes", "a_bad", "skills", "cooking"],
    4153: ["chance_card", "outcomes", "a_bad", "skills", "mechanical"],
    4154: ["chance_card", "outcomes", "a_bad", "skills", "body"],
    4155: ["chance_card", "outcomes", "a_bad", "skills", "charisma"],
    4156: ["chance_card", "outcomes", "a_bad", "skills", "creativity"],
    4157: ["chance_card", "outcomes", "a_bad", "skills", "logic"],
    4158: ["chance_card", "outcomes", "a_bad", "skills", "gardening"],
    4159: ["chance_card", "outcomes", "a_bad", "skills", "cleaning"],
    4160: ["chance_card", "outcomes", "b_good", "money"],
    4161: ["chance_card", "outcomes", "b_good", "job_level"],
    4162: ["chance_card", "outcomes", "b_good", "skills", "cooking"],
    4163: ["chance_card", "outcomes", "b_good", "skills", "mechanical"],
    4164: ["chance_card", "outcomes", "b_good", "skills", "body"],
    4165: ["chance_card", "outcomes", "b_good", "skills", "charisma"],
    4166: ["chance_card", "outcomes", "b_good", "skills", "creativity"],
    4167: ["chance_card", "outcomes", "b_good", "skills", "logic"],
    4168: ["chance_card", "outcomes", "b_good", "skills", "gardening"],
    4169: ["chance_card", "outcomes", "b_good", "skills", "cleaning"],
    4170: ["chance_card", "outcomes", "b_bad", "money"],
    4171: ["chance_card", "outcomes", "b_bad", "job_level"],
    4172: ["chance_card", "outcomes", "b_bad", "skills", "cooking"],
    4173: ["chance_card", "outcomes", "b_bad", "skills", "mechanical"],
    4174: ["chance_card", "outcomes", "b_bad", "skills", "body"],
    4175: ["chance_card", "outcomes", "b_bad", "skills", "charisma"],
    4176: ["chance_card", "outcomes", "b_bad", "skills", "creativity"],
    4177: ["chance_card", "outcomes", "b_bad", "skills", "logic"],
    4178: ["chance_card", "outcomes", "b_bad", "skills", "gardening"],
    4179: ["chance_card", "outcomes", "b_bad", "skills", "cleaning"],
};

/* Pet career: same slot IDs reused for pet-specific fields. */
export const PET_LEVEL_FIELD_BCONS: Readonly<Record<number, SpecPath>> = {
    4096: ["pay"],
    4097: ["start_hour"],
    4098: ["hours_per_day"],
    4099: ["family_friends"],
    4100: ["needed_commands"],
    4101: ["pay_cat"],
    4122: ["work_days_mask"],
    4123: ["chance_card_frequency"],
    4180: ["pto"],
    4110: ["motives", "hunger"],
    4111: ["motives", "thirst"],
    4112: ["motives", "comfort"],
    4113: ["motives", "hygiene"],
    4114: ["motives", "bladder"],
    4115: ["motives", "energy"],
    4116: ["motives", "fun"],
    4117: ["motives", "social_public"],
    4118: ["motives", "social_family"],
    4119: ["motives", "environment"],
    4120: ["motives", "mental"],
};

/* Pet career: chance-card outcome numerics — money / job_level only, plus
   chance_of_success_a/b at 0x103A and 0x104E (where adult careers store skill
   outcomes). */
export const PET_OUTCOME_BCONS: Readonly<Record<number, SpecPath>> = {
    4140: ["chance_card", "outcomes", "a_good", "money"],
    4141: ["chance_card", "outcomes", "a_good", "job_level"],
    4154: ["chance_card", "chance_of_success_a"],
    4150: ["chance_card", "outcomes", "a_bad", "money"],
    4151: ["chance_card", "outcomes", "a_bad", "job_level"],
    4160: ["chance_card", "outcomes", "b_good", "money"],
    4161: ["chance_card", "outcomes", "b_good", "job_level"],
    4174: ["chance_card", "chance_of_success_b"],
    4170: ["chance_card", "outcomes", "b_bad", "money"],
    4171: ["chance_card", "outcomes", "b_bad", "job_level"],
};

export const DEFAULT_HANDLE = "PocketArC";

/* Constant string the career UI uses to format the job-summary popup. */
export const JOB_SUMMARY_TEMPLATE =
    "Sim: $Me\rCareer Track: $Object\rJob Title: $JobTitle:17\r" +
    "Job Desc: $JobTitle:18\rLevel: $Local:1\rPerformance: $Local:2\r" +
    "Cooking: $Local:3 For Promotion: $Local:4\r" +
    "Mechanical: $Local:5  For Promotion: $Local:6\r" +
    "Body: $Local:7  For Promotion: $Local:8\r" +
    "Charisma: $Local:9  For Promotion: $Local:10\r" +
    "Creativity: $Local:11 For Promotion: $Local:12\r" +
    "Logic: $Local:13 For Promotion: $Local:14\r" +
    "Friends: $Local:15 For Promotion: $Local:16\r" +
    "Work Days: $Local:19\rStart Hour: $Local:20\rHours per Day: $Local:21";
