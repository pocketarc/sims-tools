"use client";

import { EyeIcon, XIcon } from "lucide-react";
import { Dialog as DialogPrimitive } from "radix-ui";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { asset } from "@/lib/basePath";
import { cn } from "@/lib/utils";

interface Props {
    guid: string | undefined;
    /** Path under public/, e.g. "/sims2/outfits/0x0dcc7c4d.glb". */
    glbUrl: string | undefined;
    /** Human-readable label, used in the modal title. */
    label?: string;
    className?: string;
}

/**
 * Preview button + modal that opens a `<model-viewer>` showing the outfit GLB.
 * The model-viewer package is ~250KB so we dynamic-import it the first time
 * the modal opens. Disabled gracefully when no GLB is available (custom GUID).
 */
export function OutfitPreview({ guid, glbUrl, label, className }: Props): React.ReactElement {
    const [open, setOpen] = useState(false);
    const [viewerReady, setViewerReady] = useState(false);

    useEffect(() => {
        if (open && !viewerReady) {
            void import("@google/model-viewer").then(() => setViewerReady(true));
        }
    }, [open, viewerReady]);

    if (!glbUrl) {
        return (
            <Button
                type="button"
                variant="outline"
                size="sm"
                disabled
                title="No 3D preview available for this GUID"
                className={className}
            >
                <EyeIcon /> Preview
            </Button>
        );
    }

    return (
        <DialogPrimitive.Root open={open} onOpenChange={setOpen}>
            <DialogPrimitive.Trigger asChild>
                <Button type="button" variant="outline" size="sm" className={className}>
                    <EyeIcon /> Preview
                </Button>
            </DialogPrimitive.Trigger>
            <DialogPrimitive.Portal>
                <DialogPrimitive.Overlay
                    className={cn(
                        "fixed inset-0 z-50 bg-black/60",
                        "data-[state=closed]:animate-out data-[state=closed]:fade-out-0",
                        "data-[state=open]:animate-in data-[state=open]:fade-in-0",
                    )}
                />
                <DialogPrimitive.Content
                    aria-describedby={undefined}
                    className={cn(
                        "fixed top-1/2 left-1/2 z-50 w-[92vw] max-w-3xl -translate-x-1/2 -translate-y-1/2",
                        "rounded-lg border-2 border-s2-navy-800 bg-s2-lilac-100 p-6 shadow-[0_8px_32px_rgba(0,10,92,0.4)]",
                        "data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:zoom-out-95",
                        "data-[state=open]:animate-in data-[state=open]:fade-in-0 data-[state=open]:zoom-in-95",
                    )}
                >
                    <div className="flex items-start justify-between gap-4">
                        <div className="min-w-0">
                            <DialogPrimitive.Title className="font-bold text-s2-navy-900 leading-tight">
                                {label ?? "Outfit preview"}
                            </DialogPrimitive.Title>
                            <p className="font-mono text-xs text-s2-navy-700 mt-0.5">{guid}</p>
                        </div>
                        <DialogPrimitive.Close asChild>
                            <Button type="button" variant="ghost" size="icon-sm" aria-label="Close">
                                <XIcon />
                            </Button>
                        </DialogPrimitive.Close>
                    </div>

                    <div className="mt-4 aspect-square w-full overflow-hidden rounded-md border border-s2-navy-800/30 bg-s2-navy-900">
                        {viewerReady ? (
                            <model-viewer
                                src={asset(glbUrl)}
                                alt={`Sims 2 outfit: ${label ?? guid}`}
                                camera-controls
                                auto-rotate
                                shadow-intensity="1"
                                exposure="1.1"
                                environment-image="neutral"
                                style={{ width: "100%", height: "100%", backgroundColor: "transparent" }}
                            />
                        ) : (
                            <div className="flex h-full items-center justify-center text-s2-lilac-200">
                                Loading 3D viewer…
                            </div>
                        )}
                    </div>

                    <p className="mt-3 text-xs text-s2-navy-700">
                        Drag to rotate, scroll to zoom. Mesh is shown as a headless T-pose mannequin.
                    </p>
                </DialogPrimitive.Content>
            </DialogPrimitive.Portal>
        </DialogPrimitive.Root>
    );
}
