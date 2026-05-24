"use client";

import { UploadIcon } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import type { SpecAction } from "@/hooks/useCareerSpec";
import type { IconsState } from "@/hooks/usePackageBuilder";
import { parseCareerPackage } from "@/lib/sims2/parse";
import type { IconRole } from "@/lib/sims2/spec";

interface Props {
    dispatch: React.Dispatch<SpecAction>;
    onIconsLoaded: (icons: IconsState) => void;
}

/** Returns true if the event is happening on (or inside) a file input — we want
 *  to let the native file input handle drops onto it, instead of hijacking them. */
function isOnFileInput(target: EventTarget | null): boolean {
    if (!(target instanceof Element)) {
        return false;
    }
    return !!target.closest('input[type="file"]');
}

/** Drag events expose file types as the literal string "Files" in dataTransfer.types. */
function isFileDrag(e: DragEvent): boolean {
    return e.dataTransfer ? Array.from(e.dataTransfer.types).includes("Files") : false;
}

export function PackageDropZone({ dispatch, onIconsLoaded }: Props): React.ReactElement {
    const inputRef = useRef<HTMLInputElement>(null);
    const [overlayVisible, setOverlayVisible] = useState(false);

    const importPackage = useCallback(
        async (file: File): Promise<void> => {
            try {
                const buf = await file.arrayBuffer();
                const { spec, icons } = parseCareerPackage(buf);
                dispatch({ type: "load_spec", spec });

                const iconState: IconsState = {};
                for (const [role, bytes] of Object.entries(icons) as [IconRole, Uint8Array][]) {
                    if (!bytes) {
                        continue;
                    }
                    iconState[role] = new File([bytes.slice()], `${role}.png`, { type: "image/png" });
                }
                onIconsLoaded(iconState);

                toast.success(`Imported ${spec.name || "career"}`, {
                    description: `${spec.levels.length} levels · ${Object.keys(iconState).length} icons`,
                });
            } catch (err) {
                toast.error("Couldn't read that .package", {
                    description: err instanceof Error ? err.message : String(err),
                });
            }
        },
        [dispatch, onIconsLoaded],
    );

    // Window-level drop handler. Drop anywhere on the page to import; drops onto
    // a real file input (the icon dropzones) fall through so the input gets it.
    useEffect(() => {
        function onDragEnter(e: DragEvent): void {
            if (!isFileDrag(e) || isOnFileInput(e.target)) {
                return;
            }
            setOverlayVisible(true);
        }
        function onDragOver(e: DragEvent): void {
            if (!isFileDrag(e) || isOnFileInput(e.target)) {
                return;
            }
            e.preventDefault(); // required so the drop event will fire
            if (e.dataTransfer) {
                e.dataTransfer.dropEffect = "copy";
            }
        }
        function onDragLeave(e: DragEvent): void {
            // dragleave fires constantly as the cursor crosses child boundaries;
            // only the one where relatedTarget is null means we're leaving the window.
            if (e.relatedTarget === null) {
                setOverlayVisible(false);
            }
        }
        function onDrop(e: DragEvent): void {
            setOverlayVisible(false);
            if (!isFileDrag(e) || isOnFileInput(e.target)) {
                return;
            }
            e.preventDefault();
            const file = e.dataTransfer?.files[0];
            if (file) {
                void importPackage(file);
            }
        }
        window.addEventListener("dragenter", onDragEnter);
        window.addEventListener("dragover", onDragOver);
        window.addEventListener("dragleave", onDragLeave);
        window.addEventListener("drop", onDrop);
        return () => {
            window.removeEventListener("dragenter", onDragEnter);
            window.removeEventListener("dragover", onDragOver);
            window.removeEventListener("dragleave", onDragLeave);
            window.removeEventListener("drop", onDrop);
        };
    }, [importPackage]);

    return (
        <>
            <div className="flex items-center gap-2 rounded-md border-2 border-dashed border-s2-navy-700 bg-s2-lilac-200/40 px-2 py-1">
                <input
                    ref={inputRef}
                    type="file"
                    accept=".package,application/octet-stream"
                    className="hidden"
                    onChange={(e) => {
                        const file = e.target.files?.[0];
                        if (file) {
                            void importPackage(file);
                        }
                        if (inputRef.current) {
                            inputRef.current.value = "";
                        }
                    }}
                />
                <Button
                    variant="outline"
                    size="sm"
                    type="button"
                    onClick={() => inputRef.current?.click()}
                    className="gap-1.5"
                >
                    <UploadIcon className="size-4" />
                    Import .package
                </Button>
                <span className="hidden text-xs text-s2-navy-700 sm:inline">or drop one anywhere</span>
            </div>

            {/* Full-page overlay while a file is being dragged. Lives at the very top of
                the stacking context so it sits above the sticky header and the preview pane. */}
            {overlayVisible && (
                <div
                    role="presentation"
                    className="fixed inset-0 z-[100] flex items-center justify-center bg-s2-navy-900/40 backdrop-blur-sm"
                >
                    <div className="s2-chrome flex flex-col items-center gap-3 rounded-2xl px-10 py-8 text-s2-navy-900">
                        <UploadIcon className="size-12" />
                        <p className="text-xl font-bold tracking-wide">Drop your .package file</p>
                        <p className="text-sm text-s2-navy-800">It'll populate the form.</p>
                    </div>
                </div>
            )}
        </>
    );
}
