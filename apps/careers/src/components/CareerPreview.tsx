"use client";

import { useDeferredValue, useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import type { IconSource, IconsState } from "@/hooks/usePackageBuilder";
import type { CareerSpec, DayName } from "@/lib/sims2/spec";

interface Props {
    spec: CareerSpec;
    icons: IconsState;
    /** 0-based level index currently being edited; gets a plumbob marker. */
    activeLevelIndex: number | null;
}

const DAY_LETTER: Record<DayName, string> = {
    sun: "S",
    mon: "M",
    tue: "T",
    wed: "W",
    thu: "T",
    fri: "F",
    sat: "S",
};

function Plumbob({ className }: { className?: string }): React.ReactElement {
    return (
        <svg width="14" height="18" viewBox="0 0 14 18" className={className} aria-hidden="true">
            <title>Plumbob</title>
            <defs>
                <linearGradient id="plumbob-grad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#5be856" />
                    <stop offset="55%" stopColor="#2bc944" />
                    <stop offset="100%" stopColor="#085927" />
                </linearGradient>
            </defs>
            <path d="M7 0 L14 9 L7 18 L0 9 Z" fill="url(#plumbob-grad)" stroke="#085927" strokeWidth="0.5" />
            <path d="M7 0 L14 9 L7 9 Z" fill="rgba(255,255,255,0.25)" />
        </svg>
    );
}

function IconImage({ source }: { source: IconSource | undefined }): React.ReactElement {
    const [url, setUrl] = useState<string | null>(null);
    useEffect(() => {
        if (!source) {
            setUrl(null);
            return;
        }
        if (source instanceof File) {
            const u = URL.createObjectURL(source);
            setUrl(u);
            return () => URL.revokeObjectURL(u);
        }
        setUrl(source.url);
        return;
    }, [source]);

    return (
        <div className="size-16 grid place-items-center rounded-md border-2 border-s2-navy-800 bg-s2-lilac-200 overflow-hidden shrink-0">
            {url ? (
                /* eslint-disable-next-line @next/next/no-img-element -- dynamic blob/asset URLs. */
                <img src={url} alt="" className="max-w-full max-h-full pixelated" />
            ) : (
                <span className="text-[10px] text-s2-navy-700">no icon</span>
            )}
        </div>
    );
}

function workDaysLine(days: readonly DayName[] | undefined): string {
    if (!days || days.length === 0) {
        return "—";
    }
    const order: DayName[] = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];
    return order
        .filter((d) => days.includes(d))
        .map((d) => DAY_LETTER[d])
        .join("");
}

export function CareerPreview({ spec, icons, activeLevelIndex }: Props): React.ReactElement {
    // Defer to avoid janking the form on rapid typing.
    const deferred = useDeferredValue(spec);

    return (
        <aside className="s2-chrome rounded-2xl p-0 overflow-hidden flex flex-col">
            {/* Title bar */}
            <div className="border-b-2 border-s2-navy-900 bg-s2-navy-800 px-4 py-2 text-s2-lilac-100 font-bold flex items-center justify-between">
                <span className="tracking-wide">Find a Job</span>
                <div className="flex gap-1.5">
                    <span className="size-3 rounded-full bg-s2-lilac-200 border border-s2-navy-900" />
                    <span className="size-3 rounded-full bg-s2-lilac-200 border border-s2-navy-900" />
                    <span className="size-3 rounded-full bg-s2-red border border-s2-navy-900" />
                </div>
            </div>

            {/* Hero */}
            <div className="px-4 py-3 border-b-2 border-s2-navy-800 bg-s2-lilac-400 flex items-start gap-3">
                <IconImage source={icons.medium} />
                <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                        <h2 className="font-bold text-lg text-s2-navy-900 truncate">
                            {deferred.name || <em className="opacity-60">(untitled career)</em>}
                        </h2>
                        <Badge variant="outline" className="border-s2-navy-700 text-s2-navy-900 shrink-0">
                            {deferred.age_range === "TeenElder" ? "Teen / Elder" : deferred.age_range}
                        </Badge>
                    </div>
                    <p className="text-sm text-s2-navy-900/90 mt-1 line-clamp-4">
                        {/* In-game, the career chooser actually shows level 1's description as the
                           career blurb — EA hard-codes "blank description" in the CTSS slot. Mirror
                           that so the preview matches what the player would see. */}
                        {deferred.levels[0]?.description || <em className="opacity-60">(no level 1 description)</em>}
                    </p>
                </div>
            </div>

            {/* Level ladder */}
            <div className="px-4 py-3 border-b-2 border-s2-navy-800 bg-s2-lilac-200">
                <div className="text-xs font-bold uppercase tracking-widest text-s2-navy-800 mb-2">Career path</div>
                <ol className="space-y-1.5">
                    {deferred.levels.map((lvl, i) => {
                        const active = i === activeLevelIndex;
                        return (
                            <li
                                // eslint-disable-next-line react/no-array-index-key -- positional list.
                                key={i}
                                className={`flex items-center gap-2 rounded-md px-2 py-1 border ${
                                    active
                                        ? "border-s2-plumbob bg-s2-plumbob/15"
                                        : "border-transparent hover:bg-s2-lilac-300"
                                }`}
                            >
                                {active ? (
                                    <Plumbob className="shrink-0" />
                                ) : (
                                    <span className="inline-block w-3.5 text-center text-s2-navy-700 text-xs font-bold">
                                        {i + 1}
                                    </span>
                                )}
                                <span className="flex-1 min-w-0 truncate text-sm font-semibold text-s2-navy-900">
                                    {lvl.title || <em className="opacity-50">level {i + 1}</em>}
                                </span>
                                <span className="text-xs text-s2-navy-700 tabular-nums shrink-0">
                                    §{lvl.pay ?? "—"} · {lvl.hours_per_day ?? "?"}h · {workDaysLine(lvl.work_days)}
                                </span>
                            </li>
                        );
                    })}
                </ol>
            </div>

            {/* Pay / hours table */}
            <div className="px-4 py-3 bg-s2-lilac-400 flex-1">
                <div className="text-xs font-bold uppercase tracking-widest text-s2-navy-800 mb-2">Schedule</div>
                <div className="rounded-md border-2 border-s2-navy-800 overflow-hidden">
                    <div className="grid grid-cols-[2rem_1fr_1fr_1fr] bg-s2-navy-800 text-s2-lilac-100 text-xs font-bold px-2 py-1">
                        <span>Lv</span>
                        <span>Pay</span>
                        <span>Start</span>
                        <span>Hours</span>
                    </div>
                    {deferred.levels.map((lvl, i) => (
                        <div
                            // eslint-disable-next-line react/no-array-index-key -- positional list.
                            key={i}
                            className={`grid grid-cols-[2rem_1fr_1fr_1fr] px-2 py-1 text-xs tabular-nums text-s2-navy-900 ${
                                i % 2 === 0 ? "bg-s2-lilac-100" : "bg-s2-lilac-200"
                            }`}
                        >
                            <span className="font-bold">{i + 1}</span>
                            <span>§{lvl.pay ?? "—"}</span>
                            <span>{lvl.start_hour !== undefined ? `${lvl.start_hour}:00` : "—"}</span>
                            <span>{lvl.hours_per_day ?? "—"}</span>
                        </div>
                    ))}
                </div>
            </div>
        </aside>
    );
}
