"use client";

import { HelpHint } from "@/components/form-helpers";
import { MotiveSegmentBar } from "@/components/MotiveBars";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import type { SpecAction } from "@/hooks/useCareerSpec";
import type { CareerSpec, MotiveKey } from "@/lib/sims2/spec";
import { MOTIVE_KEYS } from "@/lib/sims2/spec";

interface Props {
    spec: CareerSpec;
    dispatch: React.Dispatch<SpecAction>;
}

const MOTIVE_TOOLTIPS: Record<MotiveKey, string> = {
    hunger: "Per-shift hunger drain. Negative = hungrier (must eat).",
    thirst: "Per-shift thirst drain (Sims 2: Pets adds this for pets).",
    comfort: "Stiffness from a desk job vs. standing/active work.",
    hygiene: "Sweat earned per shift. Negative = needs a shower.",
    bladder: "Bladder fill per shift.",
    energy: "Energy spent per shift. Negative = tired after work.",
    fun: "Boredom or amusement gained.",
    social_public: "Public socialising at work (with strangers/co-workers).",
    social_family: "Family socialising deficit (away from home).",
    environment: "Office aesthetic delta.",
    mental: "Mental motive (Apartment Life / FreeTime).",
};

const PRETTY: Record<MotiveKey, string> = {
    hunger: "Hunger",
    thirst: "Thirst",
    comfort: "Comfort",
    hygiene: "Hygiene",
    bladder: "Bladder",
    energy: "Energy",
    fun: "Fun",
    social_public: "Social (public)",
    social_family: "Social (family)",
    environment: "Environment",
    mental: "Mental",
};

export function MotivesBaseline({ spec, dispatch }: Props): React.ReactElement {
    const baseline = spec.motives_baseline ?? {};
    return (
        <Card id="motives" className="s2-chrome scroll-mt-4">
            <CardHeader>
                <CardTitle className="text-s2-navy-900 font-bold text-lg">Motives baseline</CardTitle>
                <CardDescription className="text-s2-navy-800">
                    The rate at which your Sim's mood increases/decreases during their work shift.
                </CardDescription>
            </CardHeader>
            <CardContent>
                <div className="grid grid-cols-2 gap-x-4 gap-y-3 sm:grid-cols-3 lg:grid-cols-4">
                    {MOTIVE_KEYS.map((key) => {
                        const labelId = `baseline-${key}-label`;
                        return (
                            <div key={key} className="grid gap-1.5">
                                <Label id={labelId} className="gap-1">
                                    {PRETTY[key]}
                                    <HelpHint tip={MOTIVE_TOOLTIPS[key]} />
                                </Label>
                                <MotiveSegmentBar
                                    value={baseline[key] ?? 0}
                                    onSetValue={(v) => dispatch({ type: "patch_motive_baseline", key, value: v })}
                                    aria-labelledby={labelId}
                                />
                            </div>
                        );
                    })}
                </div>
            </CardContent>
        </Card>
    );
}
