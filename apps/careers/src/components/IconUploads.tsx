"use client";

import { XIcon } from "lucide-react";
import { useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import type { IconSource, IconsState } from "@/hooks/usePackageBuilder";
import type { IconRole } from "@/lib/sims2/spec";

interface Props {
    icons: IconsState;
    onChange: (next: IconsState) => void;
}

const ICON_META: Array<{ role: IconRole; size: string; description: string }> = [
    { role: "medium", size: "36 × 36", description: "Career detail icon" },
    { role: "banner", size: "120 × 27", description: "Wide banner above the career panel" },
    { role: "small_a", size: "14 × 14", description: "Small icon variant" },
    { role: "small_b", size: "14 × 14", description: "Small icon variant" },
    { role: "white", size: "24 × 24", description: "Monochrome label icon" },
];

function IconPreview({ source }: { source: IconSource | undefined }): React.ReactElement {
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

    if (!url) {
        return (
            <div className="size-12 grid place-items-center rounded-md border-2 border-dashed border-s2-navy-700 bg-s2-lilac-200 text-[10px] text-s2-navy-700">
                empty
            </div>
        );
    }
    return (
        <div className="size-12 grid place-items-center rounded-md border-2 border-s2-navy-800 bg-checker overflow-hidden">
            {/* eslint-disable-next-line @next/next/no-img-element -- object URLs / arbitrary asset URLs can't go through next/image. */}
            <img src={url} alt="" className="max-w-full max-h-full" />
        </div>
    );
}

export function IconUploads({ icons, onChange }: Props): React.ReactElement {
    function setRole(role: IconRole, source: IconSource | undefined): void {
        const next = { ...icons };
        if (source === undefined) {
            delete next[role];
        } else {
            next[role] = source;
        }
        onChange(next);
    }

    return (
        <Card id="icons" className="s2-chrome scroll-mt-4">
            <CardHeader>
                <CardTitle className="text-s2-navy-900 font-bold text-lg">
                    Icons
                    <span className="ml-2 text-xs font-normal text-s2-navy-700">
                        PNGs at exact sizes — missing roles inherit from the template
                    </span>
                </CardTitle>
            </CardHeader>
            <CardContent>
                <div className="space-y-3">
                    {ICON_META.map(({ role, size, description }) => {
                        const source = icons[role];
                        return (
                            <div
                                key={role}
                                className="flex items-center gap-3 rounded-lg border-2 border-s2-navy-800 bg-s2-lilac-200 p-2"
                            >
                                <IconPreview source={source} />
                                <div className="flex-1">
                                    <div className="flex items-center gap-2">
                                        <span className="font-bold text-s2-navy-900">{role}</span>
                                        <Badge variant="secondary" className="text-[10px]">
                                            {size}
                                        </Badge>
                                    </div>
                                    <p className="text-xs text-s2-navy-700">{description}</p>
                                    {source && !(source instanceof File) && (
                                        <p className="text-[10px] italic text-s2-navy-700">
                                            forked from selected EA career
                                        </p>
                                    )}
                                </div>
                                <Input
                                    type="file"
                                    accept="image/png"
                                    className="w-44 text-xs"
                                    onChange={(e) => {
                                        const file = e.target.files?.[0];
                                        if (file) {
                                            setRole(role, file);
                                        }
                                    }}
                                />
                                {source && (
                                    <Button
                                        variant="ghost"
                                        size="icon-sm"
                                        onClick={() => setRole(role, undefined)}
                                        aria-label={`Clear ${role}`}
                                    >
                                        <XIcon className="size-4" />
                                    </Button>
                                )}
                            </div>
                        );
                    })}
                </div>
            </CardContent>
        </Card>
    );
}
