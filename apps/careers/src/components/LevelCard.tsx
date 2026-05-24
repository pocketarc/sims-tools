"use client";

import { ArrowDownIcon, ArrowUpIcon, TrashIcon } from "lucide-react";
import { memo } from "react";
import { ChanceCardPanel } from "@/components/ChanceCardPanel";
import { HelpHint, NumberField } from "@/components/form-helpers";
import { HexCombobox } from "@/components/HexCombobox";
import { OutfitPreview } from "@/components/OutfitPreview";
import { AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import type { SpecAction } from "@/hooks/useCareerSpec";
import { useGuidOptions } from "@/lib/sims2/guid-options";
import { VEHICLE_GUIDS } from "@/lib/sims2/known-guids";
import type { DayName, Level, MotiveKey, SkillName } from "@/lib/sims2/spec";
import { DAY_NAMES, MOTIVE_KEYS, SKILL_NAMES } from "@/lib/sims2/spec";

interface Props {
    index: number;
    level: Level;
    isPet: boolean;
    canMoveUp: boolean;
    canMoveDown: boolean;
    canRemove: boolean;
    dispatch: React.Dispatch<SpecAction>;
}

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

const MOTIVE_PRETTY: Record<MotiveKey, string> = {
    hunger: "Hunger",
    thirst: "Thirst",
    comfort: "Comfort",
    hygiene: "Hygiene",
    bladder: "Bladder",
    energy: "Energy",
    fun: "Fun",
    social_public: "Social pub.",
    social_family: "Social fam.",
    environment: "Env.",
    mental: "Mental",
};

const DAY_PRETTY: Record<DayName, string> = {
    sun: "Sun",
    mon: "Mon",
    tue: "Tue",
    wed: "Wed",
    thu: "Thu",
    fri: "Fri",
    sat: "Sat",
};

function LevelCardInner({
    index,
    level,
    isPet,
    canMoveUp,
    canMoveDown,
    canRemove,
    dispatch,
}: Props): React.ReactElement {
    const workDays = new Set<DayName>(level.work_days ?? []);
    const guidOptions = useGuidOptions();

    function toggleDay(day: DayName, on: boolean): void {
        const next = new Set(workDays);
        if (on) {
            next.add(day);
        } else {
            next.delete(day);
        }
        const ordered = DAY_NAMES.filter((d) => next.has(d));
        dispatch({ type: "set_work_days", index, days: ordered });
    }

    return (
        <AccordionItem value={`level-${index}`} className="s2-chrome rounded-xl">
            <div className="flex items-center pr-2">
                <AccordionTrigger className="flex-1 px-4 py-3 text-s2-navy-900 hover:no-underline">
                    <div className="flex w-full items-center gap-3">
                        <span className="rounded-md bg-s2-navy-800 px-2 py-0.5 text-xs font-bold text-s2-lilac-100">
                            L{index + 1}
                        </span>
                        <span className="flex-1 text-left font-bold truncate">
                            {level.title || <em className="opacity-70 font-semibold">(untitled)</em>}
                        </span>
                        {level.pay !== undefined && (
                            <span className="text-xs font-bold text-s2-navy-800">§{level.pay}</span>
                        )}
                    </div>
                </AccordionTrigger>
                <div className="flex shrink-0 gap-1">
                    <Button
                        variant="ghost"
                        size="icon-sm"
                        disabled={!canMoveUp}
                        onClick={() => dispatch({ type: "move_level", index, direction: -1 })}
                        aria-label="Move up"
                    >
                        <ArrowUpIcon className="size-4" />
                    </Button>
                    <Button
                        variant="ghost"
                        size="icon-sm"
                        disabled={!canMoveDown}
                        onClick={() => dispatch({ type: "move_level", index, direction: 1 })}
                        aria-label="Move down"
                    >
                        <ArrowDownIcon className="size-4" />
                    </Button>
                    <Button
                        variant="ghost"
                        size="icon-sm"
                        disabled={!canRemove}
                        onClick={() => dispatch({ type: "remove_level", index })}
                        aria-label="Remove level"
                    >
                        <TrashIcon className="size-4" />
                    </Button>
                </div>
            </div>

            <AccordionContent className="p-5 space-y-4 bg-s2-lilac-200 border-t-2 border-s2-navy-800 rounded-b-[15px] text-s2-navy-900">
                {/* Title + description */}
                <div className="grid gap-2">
                    <Label htmlFor={`lvl-${index}-title`}>Title</Label>
                    <Input
                        id={`lvl-${index}-title`}
                        value={level.title ?? ""}
                        placeholder="e.g. Costume Sorter"
                        onChange={(e) => dispatch({ type: "patch_level", index, patch: { title: e.target.value } })}
                    />
                </div>
                <div className="grid gap-2">
                    <Label htmlFor={`lvl-${index}-desc`}>Description</Label>
                    <Textarea
                        id={`lvl-${index}-desc`}
                        rows={2}
                        value={level.description ?? ""}
                        onChange={(e) =>
                            dispatch({ type: "patch_level", index, patch: { description: e.target.value } })
                        }
                    />
                </div>

                {/* Female-pronoun variants — optional. Game falls back to the male versions if absent. */}
                <Collapsible className="border-2 border-s2-navy-700 rounded-md bg-s2-lilac-100 p-2">
                    <div className="flex items-center gap-2">
                        <CollapsibleTrigger className="flex flex-1 items-center gap-2 text-left font-semibold text-s2-navy-800 hover:text-s2-navy-900">
                            <span>Female-pronoun variants</span>
                            <span className="ml-auto text-xs opacity-70">click to toggle</span>
                        </CollapsibleTrigger>
                        <HelpHint tip="Optional overrides shown to female Sims at this level. Leave blank to use the male versions for both. EA shipped distinct gendered wording for a handful of careers (Athletic teen L2, Criminal adult L1, Culinary adult, …); most careers use identical strings in both halves." />
                    </div>
                    <CollapsibleContent className="mt-2 space-y-2">
                        <div className="grid gap-2">
                            <Label htmlFor={`lvl-${index}-title-f`}>Title (female)</Label>
                            <Input
                                id={`lvl-${index}-title-f`}
                                placeholder="defaults to the male title above"
                                value={level.title_female ?? ""}
                                onChange={(e) =>
                                    dispatch({
                                        type: "patch_level",
                                        index,
                                        patch: { title_female: e.target.value || undefined },
                                    })
                                }
                            />
                        </div>
                        <div className="grid gap-2">
                            <Label htmlFor={`lvl-${index}-desc-f`}>Description (female)</Label>
                            <Textarea
                                id={`lvl-${index}-desc-f`}
                                rows={2}
                                placeholder="defaults to the male description above"
                                value={level.description_female ?? ""}
                                onChange={(e) =>
                                    dispatch({
                                        type: "patch_level",
                                        index,
                                        patch: { description_female: e.target.value || undefined },
                                    })
                                }
                            />
                        </div>
                    </CollapsibleContent>
                </Collapsible>

                {/* Schedule */}
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                    <NumberField
                        id={`lvl-${index}-pay`}
                        label="Pay §"
                        value={level.pay}
                        onValueChange={(v) => dispatch({ type: "patch_level", index, patch: { pay: v } })}
                    />
                    <NumberField
                        id={`lvl-${index}-start`}
                        label="Start hour"
                        min={0}
                        max={23}
                        value={level.start_hour}
                        onValueChange={(v) => dispatch({ type: "patch_level", index, patch: { start_hour: v } })}
                    />
                    <NumberField
                        id={`lvl-${index}-hours`}
                        label="Hours/day"
                        min={1}
                        max={23}
                        value={level.hours_per_day}
                        onValueChange={(v) => dispatch({ type: "patch_level", index, patch: { hours_per_day: v } })}
                    />
                    <NumberField
                        id={`lvl-${index}-pto`}
                        label="PTO"
                        value={level.pto}
                        onValueChange={(v) => dispatch({ type: "patch_level", index, patch: { pto: v } })}
                    />
                    <NumberField
                        id={`lvl-${index}-ff`}
                        label="Friends needed"
                        value={level.family_friends}
                        onValueChange={(v) => dispatch({ type: "patch_level", index, patch: { family_friends: v } })}
                    />
                    <NumberField
                        id={`lvl-${index}-ccf`}
                        label="Chance %"
                        min={0}
                        max={100}
                        value={level.chance_card_frequency}
                        onValueChange={(v) =>
                            dispatch({ type: "patch_level", index, patch: { chance_card_frequency: v } })
                        }
                    />
                    <NumberField
                        id={`lvl-${index}-ls`}
                        label="Life score"
                        value={level.life_score}
                        onValueChange={(v) => dispatch({ type: "patch_level", index, patch: { life_score: v } })}
                    />
                </div>

                {/* Work days */}
                <div>
                    <Label className="text-xs mb-2 block">Work days</Label>
                    <div className="flex flex-wrap gap-3">
                        {DAY_NAMES.map((d) => {
                            const dayId = `lvl-${index}-day-${d}`;
                            return (
                                <Label
                                    key={d}
                                    htmlFor={dayId}
                                    className="flex items-center gap-1.5 font-normal cursor-pointer"
                                >
                                    <Checkbox
                                        id={dayId}
                                        checked={workDays.has(d)}
                                        onCheckedChange={(c) => toggleDay(d, c === true)}
                                    />
                                    <span className="text-sm">{DAY_PRETTY[d]}</span>
                                </Label>
                            );
                        })}
                    </div>
                </div>

                {/* Pet vs adult pay/commands */}
                {isPet && (
                    <div className="grid grid-cols-2 gap-3">
                        <NumberField
                            id={`lvl-${index}-commands`}
                            label="Commands needed"
                            value={level.needed_commands}
                            onValueChange={(v) =>
                                dispatch({ type: "patch_level", index, patch: { needed_commands: v } })
                            }
                        />
                        <NumberField
                            id={`lvl-${index}-paycat`}
                            label="Pay (cats) §"
                            value={level.pay_cat}
                            onValueChange={(v) => dispatch({ type: "patch_level", index, patch: { pay_cat: v } })}
                        />
                    </div>
                )}

                {/* Skill reqs (adult/teen-elder only) */}
                {!isPet && (
                    <div>
                        <Label className="text-xs mb-2 block">Skill requirements (visible levels, fractions OK)</Label>
                        <div className="grid grid-cols-4 gap-2">
                            {SKILL_NAMES.map((skill) => (
                                <NumberField
                                    key={skill}
                                    id={`lvl-${index}-skill-${skill}`}
                                    label={SKILL_PRETTY[skill]}
                                    step={0.5}
                                    min={0}
                                    max={10}
                                    value={level.skill_reqs?.[skill]}
                                    onValueChange={(v) =>
                                        dispatch({ type: "patch_level_skill", index, key: skill, value: v })
                                    }
                                />
                            ))}
                        </div>
                    </div>
                )}

                {/* Motive deltas */}
                <div>
                    <Label className="text-xs mb-2 block">Motive deltas (added to baseline)</Label>
                    <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
                        {MOTIVE_KEYS.map((m) => (
                            <NumberField
                                key={m}
                                id={`lvl-${index}-motive-${m}`}
                                label={MOTIVE_PRETTY[m]}
                                value={level.motives?.[m]}
                                onValueChange={(v) => dispatch({ type: "patch_level_motive", index, key: m, value: v })}
                            />
                        ))}
                    </div>
                </div>

                {/* Vehicle / outfit GUIDs */}
                <div className="grid grid-cols-2 gap-3">
                    <div className="grid gap-1">
                        <Label htmlFor={`lvl-${index}-vehicle`} className="text-xs">
                            Vehicle GUID (hex, optional)
                        </Label>
                        <HexCombobox
                            id={`lvl-${index}-vehicle`}
                            placeholder="0x0C85AE14"
                            value={typeof level.vehicle_guid === "string" ? level.vehicle_guid : undefined}
                            onChange={(v) => dispatch({ type: "patch_level", index, patch: { vehicle_guid: v } })}
                            options={VEHICLE_GUIDS}
                        />
                    </div>
                    <div className="grid gap-1">
                        <Label htmlFor={`lvl-${index}-outfit`} className="text-xs">
                            Outfit GUID (hex, optional)
                        </Label>
                        <div className="flex items-start gap-2">
                            <div className="flex-1 min-w-0">
                                <HexCombobox
                                    id={`lvl-${index}-outfit`}
                                    placeholder="0x8CE5EA26"
                                    value={typeof level.outfit_guid === "string" ? level.outfit_guid : undefined}
                                    onChange={(v) =>
                                        dispatch({ type: "patch_level", index, patch: { outfit_guid: v } })
                                    }
                                    options={guidOptions.outfits}
                                />
                            </div>
                            {(() => {
                                const v = typeof level.outfit_guid === "string" ? level.outfit_guid : undefined;
                                const match = v
                                    ? guidOptions.outfits.find((o) => o.value.toUpperCase() === v.toUpperCase())
                                    : undefined;
                                return <OutfitPreview guid={v} glbUrl={match?.glb} label={match?.label} />;
                            })()}
                        </div>
                    </div>
                </div>

                {/* Chance card */}
                <ChanceCardPanel levelIndex={index} card={level.chance_card} isPet={isPet} dispatch={dispatch} />
            </AccordionContent>
        </AccordionItem>
    );
}

export const LevelCard = memo(LevelCardInner);
