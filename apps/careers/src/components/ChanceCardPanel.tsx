"use client";

import { TrashIcon } from "lucide-react";
import { memo } from "react";
import { NumberField } from "@/components/form-helpers";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Separator } from "@/components/ui/separator";
import { Textarea } from "@/components/ui/textarea";
import type { SpecAction } from "@/hooks/useCareerSpec";
import { makeEmptyChanceCard } from "@/hooks/useCareerSpec";
import type { ChanceCard, ChanceCardOutcome, OutcomeKey, SkillName } from "@/lib/sims2/spec";
import { SKILL_NAMES } from "@/lib/sims2/spec";

interface Props {
    levelIndex: number;
    card: ChanceCard | undefined;
    isPet: boolean;
    dispatch: React.Dispatch<SpecAction>;
}

const OUTCOME_LABELS: Record<OutcomeKey, string> = {
    a_good: "A — good outcome",
    a_bad: "A — bad outcome",
    b_good: "B — good outcome",
    b_bad: "B — bad outcome",
};

const SKILL_PRETTY: Record<SkillName, string> = {
    cooking: "Cooking",
    mechanical: "Mech.",
    body: "Body",
    charisma: "Charisma",
    creativity: "Creat.",
    logic: "Logic",
    gardening: "Garden",
    cleaning: "Clean",
};

function OutcomeEditor({
    levelIndex,
    outcome,
    block,
    isPet,
    dispatch,
}: {
    levelIndex: number;
    outcome: OutcomeKey;
    block: ChanceCardOutcome | undefined;
    isPet: boolean;
    dispatch: React.Dispatch<SpecAction>;
}): React.ReactElement {
    return (
        <div className="rounded-lg border-2 border-s2-navy-800 bg-s2-lilac-200 p-3 space-y-2">
            <div className="text-xs font-bold uppercase tracking-wide text-s2-navy-700">{OUTCOME_LABELS[outcome]}</div>
            <Textarea
                rows={2}
                placeholder="What happens after the player picks this and it resolves…"
                value={block?.text ?? ""}
                onChange={(e) =>
                    dispatch({
                        type: "patch_outcome",
                        index: levelIndex,
                        outcome,
                        patch: { text: e.target.value },
                    })
                }
            />
            <div className="grid grid-cols-2 gap-2">
                <NumberField
                    id={`outcome-${levelIndex}-${outcome}-money`}
                    label="Money §"
                    value={block?.money}
                    onValueChange={(v) =>
                        dispatch({ type: "patch_outcome", index: levelIndex, outcome, patch: { money: v } })
                    }
                />
                <NumberField
                    id={`outcome-${levelIndex}-${outcome}-job`}
                    label="Job level Δ"
                    value={block?.job_level}
                    onValueChange={(v) =>
                        dispatch({ type: "patch_outcome", index: levelIndex, outcome, patch: { job_level: v } })
                    }
                />
            </div>
            {!isPet && (
                <div>
                    <div className="text-xs mb-1 text-s2-navy-700">Skill deltas</div>
                    <div className="grid grid-cols-4 gap-1.5">
                        {SKILL_NAMES.map((skill) => (
                            <NumberField
                                key={skill}
                                id={`outcome-${levelIndex}-${outcome}-${skill}`}
                                label={SKILL_PRETTY[skill]}
                                step={0.1}
                                value={block?.skills?.[skill]}
                                onValueChange={(v) =>
                                    dispatch({
                                        type: "patch_outcome_skill",
                                        index: levelIndex,
                                        outcome,
                                        skill,
                                        value: v,
                                    })
                                }
                            />
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}

function ChanceCardPanelInner({ levelIndex, card, isPet, dispatch }: Props): React.ReactElement {
    if (!card) {
        return (
            <Button
                variant="outline"
                size="sm"
                onClick={() =>
                    dispatch({
                        type: "patch_chance_card",
                        index: levelIndex,
                        patch: makeEmptyChanceCard(),
                    })
                }
            >
                + Add chance card
            </Button>
        );
    }

    const outcomes = card.outcomes ?? {};

    return (
        <div className="rounded-lg border-2 border-s2-navy-800 bg-s2-lilac-100 p-3 space-y-3">
            <div className="flex items-center justify-between">
                <h4 className="font-bold text-s2-navy-900">Chance card</h4>
                <Button
                    variant="ghost"
                    size="icon-sm"
                    onClick={() => dispatch({ type: "remove_chance_card", index: levelIndex })}
                    aria-label="Remove chance card"
                >
                    <TrashIcon className="size-4" />
                </Button>
            </div>

            <Textarea
                rows={3}
                placeholder="The scenario shown when the card pops…"
                value={card.prompt ?? ""}
                onChange={(e) =>
                    dispatch({ type: "patch_chance_card", index: levelIndex, patch: { prompt: e.target.value } })
                }
            />

            <div className="grid grid-cols-2 gap-2">
                <div className="grid gap-1">
                    <Label className="text-xs">Choice A</Label>
                    <Input
                        placeholder="Take the deal"
                        value={card.choice_a ?? ""}
                        onChange={(e) =>
                            dispatch({
                                type: "patch_chance_card",
                                index: levelIndex,
                                patch: { choice_a: e.target.value },
                            })
                        }
                    />
                </div>
                <div className="grid gap-1">
                    <Label className="text-xs">Choice B</Label>
                    <Input
                        placeholder="Pass on it"
                        value={card.choice_b ?? ""}
                        onChange={(e) =>
                            dispatch({
                                type: "patch_chance_card",
                                index: levelIndex,
                                patch: { choice_b: e.target.value },
                            })
                        }
                    />
                </div>
            </div>

            {isPet && (
                <div className="grid grid-cols-2 gap-2">
                    <NumberField
                        id={`pet-chance-a-${levelIndex}`}
                        label="Chance A succeeds (0-100)"
                        min={0}
                        max={100}
                        value={card.chance_of_success_a}
                        onValueChange={(v) =>
                            dispatch({
                                type: "patch_chance_card",
                                index: levelIndex,
                                patch: { chance_of_success_a: v },
                            })
                        }
                    />
                    <NumberField
                        id={`pet-chance-b-${levelIndex}`}
                        label="Chance B succeeds (0-100)"
                        min={0}
                        max={100}
                        value={card.chance_of_success_b}
                        onValueChange={(v) =>
                            dispatch({
                                type: "patch_chance_card",
                                index: levelIndex,
                                patch: { chance_of_success_b: v },
                            })
                        }
                    />
                </div>
            )}

            <Separator />

            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                {(["a_good", "a_bad", "b_good", "b_bad"] as const).map((key) => (
                    <OutcomeEditor
                        key={key}
                        levelIndex={levelIndex}
                        outcome={key}
                        block={outcomes[key]}
                        isPet={isPet}
                        dispatch={dispatch}
                    />
                ))}
            </div>
        </div>
    );
}

export const ChanceCardPanel = memo(ChanceCardPanelInner);
