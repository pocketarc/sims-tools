"use client";

import { EyeIcon } from "lucide-react";
import { useEffect, useState } from "react";
import { BuildButton } from "@/components/BuildButton";
import { CareerPicker } from "@/components/CareerPicker";
import { CareerPreview } from "@/components/CareerPreview";
import { IconUploads } from "@/components/IconUploads";
import { IdentityFields } from "@/components/IdentityFields";
import { LevelList } from "@/components/LevelList";
import { MotivesBaseline } from "@/components/MotivesBaseline";
import { PackageDropZone } from "@/components/PackageDropZone";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { useCareerSpec } from "@/hooks/useCareerSpec";
import { type IconsState, usePackageBuilder } from "@/hooks/usePackageBuilder";

// eslint-disable-next-line import/no-default-export -- required by Next.js pages.
export default function Page(): React.ReactElement {
    const [spec, dispatch] = useCareerSpec();
    const [icons, setIcons] = useState<IconsState>({});
    const { build, building, preload } = usePackageBuilder();

    // Warm template + GUID caches as soon as the form mounts (and on age-range switch)
    // so the user's first build feels instant.
    useEffect(() => {
        preload(spec.age_range);
    }, [spec.age_range, preload]);

    const preview = <CareerPreview spec={spec} icons={icons} activeLevelIndex={null} />;

    return (
        <div className="min-h-screen">
            {/* Sticky top strip — picker + jump links */}
            <header className="sticky top-0 z-30 border-b-[3px] border-s2-navy-800 bg-s2-lilac-700 px-4 py-3 shadow-[0_4px_10px_rgba(0,10,92,0.25)]">
                <div className="mx-auto max-w-7xl flex flex-wrap items-center gap-3">
                    <h1 className="font-bold text-lg text-s2-lilac-100 tracking-wide">🎮 Sims 2 Career Builder</h1>
                    <div className="ml-auto flex items-center gap-2">
                        <CareerPicker dispatch={dispatch} onIconsLoaded={setIcons} />
                        <PackageDropZone dispatch={dispatch} onIconsLoaded={setIcons} />
                        {/* Mobile-only preview toggle */}
                        <div className="lg:hidden">
                            <Sheet>
                                <SheetTrigger asChild>
                                    <Button variant="outline" size="sm">
                                        <EyeIcon className="size-4" /> Preview
                                    </Button>
                                </SheetTrigger>
                                <SheetContent
                                    side="right"
                                    className="w-[420px] max-w-[90vw] p-4 bg-transparent border-0"
                                >
                                    <SheetHeader className="sr-only">
                                        <SheetTitle>Career preview</SheetTitle>
                                        <SheetDescription>
                                            Live in-game preview of the career you are authoring.
                                        </SheetDescription>
                                    </SheetHeader>
                                    {preview}
                                </SheetContent>
                            </Sheet>
                        </div>
                    </div>
                </div>
            </header>

            {/* Two-pane content */}
            <div className="mx-auto max-w-7xl px-4 py-6 grid gap-6 lg:grid-cols-[minmax(0,1fr)_420px]">
                <main className="space-y-5 min-w-0">
                    <IdentityFields spec={spec} dispatch={dispatch} />
                    <MotivesBaseline spec={spec} dispatch={dispatch} />
                    <LevelList spec={spec} dispatch={dispatch} />
                    <IconUploads icons={icons} onChange={setIcons} />

                    {/* Sticky build bar at bottom of left column */}
                    <div className="sticky bottom-4 z-20 pt-4">
                        <div className="s2-chrome rounded-2xl p-3">
                            <BuildButton spec={spec} icons={icons} build={build} building={building} />
                        </div>
                    </div>
                </main>

                {/* Right pane — sticky on desktop, hidden on mobile (use Sheet instead). */}
                <aside className="hidden lg:block">
                    <div className="sticky top-20">{preview}</div>
                </aside>
            </div>
        </div>
    );
}
