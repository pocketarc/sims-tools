"use client";

import { useState } from "react";
import { HelpHint } from "@/components/form-helpers";
import { HexCombobox } from "@/components/HexCombobox";
import {
    AlertDialog,
    AlertDialogAction,
    AlertDialogCancel,
    AlertDialogContent,
    AlertDialogDescription,
    AlertDialogFooter,
    AlertDialogHeader,
    AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { SpecAction } from "@/hooks/useCareerSpec";
import { asset } from "@/lib/basePath";
import { formatGuid, loadKnownGuids, pickGuid } from "@/lib/sims2/guid";
import { useGuidOptions } from "@/lib/sims2/guid-options";
import type { AgeRange, CareerSpec } from "@/lib/sims2/spec";

interface Props {
    spec: CareerSpec;
    dispatch: React.Dispatch<SpecAction>;
}

export function IdentityFields({ spec, dispatch }: Props): React.ReactElement {
    const [pendingAgeRange, setPendingAgeRange] = useState<AgeRange | null>(null);
    const guidOptions = useGuidOptions();

    function requestAgeRange(next: AgeRange): void {
        if (next === spec.age_range) {
            return;
        }
        // No data yet — switch silently.
        const hasData =
            spec.name.length > 0 || spec.levels.some((l) => l.title || l.description || l.pay !== undefined);
        if (!hasData) {
            dispatch({ type: "patch_top", patch: { age_range: next } });
            return;
        }
        setPendingAgeRange(next);
    }

    async function autoPickGuid(): Promise<void> {
        const known = await fetch(asset("/sims2/known_guids.json"))
            .then((r) => r.json() as Promise<number[]>)
            .then(loadKnownGuids);
        dispatch({ type: "patch_top", patch: { guid: formatGuid(pickGuid(known)) } });
    }

    const isAdultOrPet = spec.age_range === "Adult" || spec.age_range === "Pet";
    const isTeenElder = spec.age_range === "TeenElder";

    return (
        <Card id="identity" className="s2-chrome scroll-mt-4">
            <CardHeader>
                <CardTitle className="text-s2-navy-900 font-bold text-lg">Identity</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
                <div className="grid gap-2">
                    <Label htmlFor="career-name">Name</Label>
                    <Input
                        id="career-name"
                        placeholder="e.g. Pumpkin Patch Hand"
                        value={spec.name}
                        onChange={(e) => dispatch({ type: "patch_top", patch: { name: e.target.value } })}
                    />
                </div>

                <div className="grid gap-2">
                    <Label>Age range</Label>
                    <div role="radiogroup" aria-label="Age range" className="flex gap-2">
                        {(["Adult", "TeenElder", "Pet"] as const).map((r) => {
                            const selected = spec.age_range === r;
                            return (
                                <Button
                                    key={r}
                                    type="button"
                                    role="radio"
                                    aria-checked={selected}
                                    variant={selected ? "default" : "outline"}
                                    onClick={() => requestAgeRange(r)}
                                >
                                    {r === "TeenElder" ? "Teen / Elder" : r}
                                </Button>
                            );
                        })}
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className="grid gap-2">
                        <Label htmlFor="handle">Modder handle</Label>
                        <Input
                            id="handle"
                            placeholder="PocketArC"
                            value={spec.handle ?? ""}
                            onChange={(e) =>
                                dispatch({
                                    type: "patch_top",
                                    patch: { handle: e.target.value || undefined },
                                })
                            }
                        />
                    </div>
                    <div className="grid gap-2">
                        <Label htmlFor="guid">GUID</Label>
                        <div className="flex gap-2">
                            <Input
                                id="guid"
                                placeholder="auto-pick"
                                value={typeof spec.guid === "string" ? spec.guid : ""}
                                onChange={(e) =>
                                    dispatch({
                                        type: "patch_top",
                                        patch: { guid: e.target.value || undefined },
                                    })
                                }
                                className="font-mono"
                            />
                            <Button variant="outline" type="button" onClick={() => void autoPickGuid()}>
                                Pick
                            </Button>
                        </div>
                    </div>
                </div>

                {/* Conditional advanced GUIDs depending on age range. */}
                {isAdultOrPet && (
                    <div className="grid grid-cols-2 gap-4">
                        <div className="grid gap-2">
                            <Label htmlFor="career-reward-guid" className="gap-1">
                                Career reward GUID
                                <HelpHint tip="Hex GUID of the buyable career-reward object (the trophy / decoration Sims earn for topping the career). Leave blank to zero it out — no reward is granted, and the template's reward (Justice Brick for adult, Pets Security's reward for pet) is NOT inherited." />
                            </Label>
                            <HexCombobox
                                id="career-reward-guid"
                                placeholder="e.g. 0xAB12CD34"
                                value={
                                    typeof spec.career_reward_guid === "string" ? spec.career_reward_guid : undefined
                                }
                                onChange={(v) => dispatch({ type: "patch_top", patch: { career_reward_guid: v } })}
                                options={[]}
                            />
                        </div>
                        <div className="grid gap-2">
                            <Label htmlFor="career-top-memory-guid" className="gap-1">
                                Top-of-career memory GUID
                                <HelpHint tip="Hex GUID of the memory token a Sim earns at the top of the career. Leave blank to use a placeholder (0x00010000) — no real memory awarded, but the template's memory (e.g. 'became top of Law Enforcement') won't leak in either." />
                            </Label>
                            <HexCombobox
                                id="career-top-memory-guid"
                                placeholder="placeholder (0x00010000)"
                                value={
                                    typeof spec.career_top_memory_guid === "string"
                                        ? spec.career_top_memory_guid
                                        : undefined
                                }
                                onChange={(v) => dispatch({ type: "patch_top", patch: { career_top_memory_guid: v } })}
                                options={[]}
                            />
                        </div>
                    </div>
                )}

                {isTeenElder && (
                    <div className="grid gap-2">
                        <Label htmlFor="upgrades-to-guid" className="gap-1">
                            Upgrades to (adult career GUID)
                            <HelpHint tip="Hex GUID of the adult career a teen Sim auto-transfers into on ageing up. Leave blank and the teen lands jobless on age-up." />
                        </Label>
                        <HexCombobox
                            id="upgrades-to-guid"
                            placeholder="leave blank for no auto-upgrade"
                            value={typeof spec.upgrades_to_guid === "string" ? spec.upgrades_to_guid : undefined}
                            onChange={(v) => dispatch({ type: "patch_top", patch: { upgrades_to_guid: v } })}
                            options={guidOptions.adultCareers}
                        />
                    </div>
                )}
            </CardContent>

            <AlertDialog open={pendingAgeRange !== null} onOpenChange={(open) => !open && setPendingAgeRange(null)}>
                <AlertDialogContent className="s2-chrome">
                    <AlertDialogHeader>
                        <AlertDialogTitle className="text-s2-navy-900 font-bold">Switch age range?</AlertDialogTitle>
                        <AlertDialogDescription className="text-s2-navy-800">
                            Pets and humans have incompatible schemas — pet careers use <code>needed_commands</code> /{" "}
                            <code>pay_cat</code> instead of skill requirements, and a different baseline template.
                            Switching will keep your current levels but some fields may no longer apply.
                        </AlertDialogDescription>
                    </AlertDialogHeader>
                    <AlertDialogFooter>
                        <AlertDialogCancel>Cancel</AlertDialogCancel>
                        <AlertDialogAction
                            onClick={() => {
                                if (pendingAgeRange) {
                                    dispatch({ type: "patch_top", patch: { age_range: pendingAgeRange } });
                                }
                                setPendingAgeRange(null);
                            }}
                        >
                            Switch
                        </AlertDialogAction>
                    </AlertDialogFooter>
                </AlertDialogContent>
            </AlertDialog>
        </Card>
    );
}
