"use client";

import { type Dispatch, useReducer } from "react";
import type {
    AgeRange,
    CareerSpec,
    ChanceCard,
    ChanceCardOutcome,
    DayName,
    Level,
    MotiveKey,
    OutcomeKey,
    SkillName,
} from "@/lib/sims2/spec";

/* ---------- Action types ---------- */

export type SpecAction =
    | { type: "load_spec"; spec: CareerSpec }
    | { type: "reset"; ageRange: AgeRange }
    | { type: "patch_top"; patch: Partial<Omit<CareerSpec, "levels">> }
    | { type: "patch_motive_baseline"; key: MotiveKey; value: number | undefined }
    | { type: "add_level" }
    | { type: "remove_level"; index: number }
    | { type: "move_level"; index: number; direction: -1 | 1 }
    | { type: "patch_level"; index: number; patch: Partial<Level> }
    | { type: "patch_level_motive"; index: number; key: MotiveKey; value: number | undefined }
    | { type: "patch_level_skill"; index: number; key: SkillName; value: number | undefined }
    | { type: "set_work_days"; index: number; days: DayName[] }
    | { type: "add_chance_card"; index: number }
    | { type: "remove_chance_card"; index: number }
    | { type: "patch_chance_card"; index: number; patch: Partial<ChanceCard> }
    | { type: "patch_outcome"; index: number; outcome: OutcomeKey; patch: Partial<ChanceCardOutcome> }
    | { type: "patch_outcome_skill"; index: number; outcome: OutcomeKey; skill: SkillName; value: number | undefined };

/* ---------- Factories ---------- */

export function makeEmptyLevel(): Level {
    return {
        title: "",
        description: "",
        work_days: ["mon", "tue", "wed", "thu", "fri"],
    };
}

export function makeEmptySpec(ageRange: AgeRange = "Adult"): CareerSpec {
    return {
        name: "",
        description: "",
        age_range: ageRange,
        levels: [makeEmptyLevel()],
    };
}

export function maxLevelsFor(ageRange: AgeRange): number {
    if (ageRange === "Pet") {
        return 4;
    }
    if (ageRange === "TeenElder") {
        return 6;
    }
    return 10;
}

export function makeEmptyChanceCard(): ChanceCard {
    return {
        prompt: "",
        choice_a: "",
        choice_b: "",
        outcomes: {
            a_good: { text: "" },
            a_bad: { text: "" },
            b_good: { text: "" },
            b_bad: { text: "" },
        },
    };
}

/* ---------- Reducer helpers ---------- */

function updateLevel(spec: CareerSpec, index: number, fn: (lvl: Level) => Level): CareerSpec {
    return { ...spec, levels: spec.levels.map((lvl, i) => (i === index ? fn(lvl) : lvl)) };
}

function setPartial<K extends string, V>(
    obj: Partial<Record<K, V>> | undefined,
    key: K,
    value: V | undefined,
): Partial<Record<K, V>> {
    const next: Partial<Record<K, V>> = obj ? { ...obj } : {};
    if (value === undefined) {
        delete next[key];
    } else {
        next[key] = value;
    }
    return next;
}

/* ---------- Reducer ---------- */

function reducer(state: CareerSpec, action: SpecAction): CareerSpec {
    switch (action.type) {
        case "load_spec":
            return action.spec;

        case "reset":
            return makeEmptySpec(action.ageRange);

        case "patch_top":
            return { ...state, ...action.patch };

        case "patch_motive_baseline": {
            const baseline = setPartial<MotiveKey, number>(state.motives_baseline, action.key, action.value);
            return { ...state, motives_baseline: baseline };
        }

        case "add_level": {
            if (state.levels.length >= maxLevelsFor(state.age_range)) {
                return state;
            }
            return { ...state, levels: [...state.levels, makeEmptyLevel()] };
        }

        case "remove_level": {
            if (state.levels.length <= 1) {
                return state;
            }
            return { ...state, levels: state.levels.filter((_, i) => i !== action.index) };
        }

        case "move_level": {
            const target = action.index + action.direction;
            if (target < 0 || target >= state.levels.length) {
                return state;
            }
            const levels = state.levels.slice();
            const [moved] = levels.splice(action.index, 1);
            if (moved !== undefined) {
                levels.splice(target, 0, moved);
            }
            return { ...state, levels };
        }

        case "patch_level":
            return updateLevel(state, action.index, (lvl) => ({ ...lvl, ...action.patch }));

        case "patch_level_motive":
            return updateLevel(state, action.index, (lvl) => ({
                ...lvl,
                motives: setPartial<MotiveKey, number>(lvl.motives, action.key, action.value),
            }));

        case "patch_level_skill":
            return updateLevel(state, action.index, (lvl) => ({
                ...lvl,
                skill_reqs: setPartial<SkillName, number>(lvl.skill_reqs, action.key, action.value),
            }));

        case "set_work_days":
            return updateLevel(state, action.index, (lvl) => ({ ...lvl, work_days: action.days }));

        case "add_chance_card":
            return updateLevel(state, action.index, (lvl) =>
                lvl.chance_card ? lvl : { ...lvl, chance_card: makeEmptyChanceCard() },
            );

        case "remove_chance_card":
            return updateLevel(state, action.index, (lvl) => {
                const { chance_card: _, ...rest } = lvl;
                return rest;
            });

        case "patch_chance_card":
            return updateLevel(state, action.index, (lvl) => ({
                ...lvl,
                chance_card: { ...(lvl.chance_card ?? makeEmptyChanceCard()), ...action.patch },
            }));

        case "patch_outcome":
            return updateLevel(state, action.index, (lvl) => {
                const card = lvl.chance_card ?? makeEmptyChanceCard();
                const oldOutcome = card.outcomes?.[action.outcome] ?? {};
                return {
                    ...lvl,
                    chance_card: {
                        ...card,
                        outcomes: { ...(card.outcomes ?? {}), [action.outcome]: { ...oldOutcome, ...action.patch } },
                    },
                };
            });

        case "patch_outcome_skill":
            return updateLevel(state, action.index, (lvl) => {
                const card = lvl.chance_card ?? makeEmptyChanceCard();
                const oldOutcome = card.outcomes?.[action.outcome] ?? {};
                const skills = setPartial<SkillName, number>(oldOutcome.skills, action.skill, action.value);
                return {
                    ...lvl,
                    chance_card: {
                        ...card,
                        outcomes: { ...(card.outcomes ?? {}), [action.outcome]: { ...oldOutcome, skills } },
                    },
                };
            });

        default: {
            const _exhaustive: never = action;
            void _exhaustive;
            return state;
        }
    }
}

export function useCareerSpec(initial?: CareerSpec): [CareerSpec, Dispatch<SpecAction>] {
    return useReducer(reducer, initial ?? makeEmptySpec());
}
