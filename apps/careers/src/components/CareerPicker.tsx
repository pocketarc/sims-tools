"use client";

import { useEffect, useState } from "react";
import {
    Select,
    SelectContent,
    SelectGroup,
    SelectItem,
    SelectLabel,
    SelectTrigger,
    SelectValue,
} from "@/components/ui/select";
import type { SpecAction } from "@/hooks/useCareerSpec";
import { makeEmptySpec } from "@/hooks/useCareerSpec";
import type { IconsState } from "@/hooks/usePackageBuilder";
import { asset } from "@/lib/basePath";
import type { CareerSpec, IconRole } from "@/lib/sims2/spec";
import { ICON_ROLES } from "@/lib/sims2/spec";

interface IndexEntry {
    id: string;
    name: string;
    description: string;
    age_range: string;
    level_count: number;
    pack: string;
    variant: string;
    has_icon: boolean;
}

interface Props {
    dispatch: React.Dispatch<SpecAction>;
    onIconsLoaded: (icons: IconsState) => void;
}

const ICON_FILENAME: Record<IconRole, string> = {
    medium: "medium.png",
    banner: "banner.png",
    small_a: "small_a.png",
    small_b: "small_b.png",
    white: "white.png",
};

function packLabel(pack: string, fallback: Record<string, string>): string {
    return fallback[pack] ?? pack.charAt(0).toUpperCase() + pack.slice(1);
}

export function CareerPicker({ dispatch, onIconsLoaded }: Props): React.ReactElement {
    const [entries, setEntries] = useState<IndexEntry[]>([]);
    const [packLabels, setPackLabels] = useState<Record<string, string>>({});
    const [selected, setSelected] = useState<string>("__blank__");

    useEffect(() => {
        let cancelled = false;
        void Promise.all([
            fetch(asset("/sims2/careers-index.json")).then((r) => r.json() as Promise<IndexEntry[]>),
            fetch(asset("/sims2/pack-labels.json")).then((r) => r.json() as Promise<Record<string, string>>),
        ]).then(([idx, labels]) => {
            if (cancelled) {
                return;
            }
            setEntries(idx);
            setPackLabels(labels);
        });
        return () => {
            cancelled = true;
        };
    }, []);

    async function selectCareer(id: string): Promise<void> {
        setSelected(id);
        if (id === "__blank__") {
            dispatch({ type: "load_spec", spec: makeEmptySpec("Adult") });
            onIconsLoaded({});
            return;
        }
        const entry = entries.find((e) => e.id === id);
        if (!entry) {
            return;
        }
        const spec = (await fetch(asset(`/sims2/careers/${id}/spec.json`)).then((r) => r.json())) as CareerSpec;
        dispatch({ type: "load_spec", spec });

        // Preload icon URLs (lazy-fetched only at build time).
        const icons: IconsState = {};
        for (const role of ICON_ROLES) {
            icons[role] = { url: asset(`/sims2/careers/${id}/${ICON_FILENAME[role]}`) };
        }
        onIconsLoaded(icons);
    }

    const byPack = new Map<string, IndexEntry[]>();
    for (const e of entries) {
        const list = byPack.get(e.pack) ?? [];
        list.push(e);
        byPack.set(e.pack, list);
    }
    const sortedPacks = [...byPack.keys()].sort();

    return (
        <Select value={selected} onValueChange={(v) => void selectCareer(v)}>
            <SelectTrigger id="career-picker" className="min-w-72 s2-chrome text-s2-navy-900">
                <SelectValue placeholder="Start from a blank career or fork…" />
            </SelectTrigger>
            <SelectContent className="s2-chrome max-h-96">
                <SelectItem value="__blank__">✨ Blank career</SelectItem>
                {sortedPacks.map((pack) => {
                    const items = byPack.get(pack) ?? [];
                    return (
                        <SelectGroup key={pack}>
                            <SelectLabel className="text-s2-navy-700">{packLabel(pack, packLabels)}</SelectLabel>
                            {items.map((e) => (
                                <SelectItem key={e.id} value={e.id}>
                                    {e.name}{" "}
                                    <span className="text-xs opacity-70">
                                        ({e.age_range}, {e.level_count} lv)
                                    </span>
                                </SelectItem>
                            ))}
                        </SelectGroup>
                    );
                })}
            </SelectContent>
        </Select>
    );
}
