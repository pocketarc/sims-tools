"use client";

import { PlusIcon } from "lucide-react";
import { LevelCard } from "@/components/LevelCard";
import { Accordion } from "@/components/ui/accordion";
import { Button } from "@/components/ui/button";
import type { SpecAction } from "@/hooks/useCareerSpec";
import { maxLevelsFor } from "@/hooks/useCareerSpec";
import type { CareerSpec } from "@/lib/sims2/spec";

interface Props {
    spec: CareerSpec;
    dispatch: React.Dispatch<SpecAction>;
}

export function LevelList({ spec, dispatch }: Props): React.ReactElement {
    const max = maxLevelsFor(spec.age_range);
    const canAdd = spec.levels.length < max;
    const isPet = spec.age_range === "Pet";

    return (
        <section id="levels" className="space-y-3 scroll-mt-4">
            <div className="flex items-center justify-between px-1">
                <h2 className="text-s2-navy-900 font-bold text-lg">
                    Levels
                    <span className="ml-2 text-xs font-normal text-s2-navy-700">
                        {spec.levels.length} / {max} {spec.age_range === "TeenElder" ? "(teen/elder)" : ""}
                    </span>
                </h2>
                <Button size="sm" variant="outline" disabled={!canAdd} onClick={() => dispatch({ type: "add_level" })}>
                    <PlusIcon className="size-4" />
                    Add level
                </Button>
            </div>
            <Accordion type="multiple" className="space-y-3" defaultValue={["level-0"]}>
                {spec.levels.map((lvl, i) => (
                    <LevelCard
                        // eslint-disable-next-line react/no-array-index-key -- levels are positional; using object identity would break Accordion's value-by-index pattern.
                        key={i}
                        index={i}
                        level={lvl}
                        isPet={isPet}
                        canMoveUp={i > 0}
                        canMoveDown={i < spec.levels.length - 1}
                        canRemove={spec.levels.length > 1}
                        dispatch={dispatch}
                    />
                ))}
            </Accordion>
        </section>
    );
}
