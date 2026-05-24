"use client";

import { DownloadIcon, Loader2Icon } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import type { IconsState, PreparedBuild } from "@/hooks/usePackageBuilder";
import { downloadBytes } from "@/lib/download";
import { formatGuid } from "@/lib/sims2/guid";
import type { CareerSpec } from "@/lib/sims2/spec";

interface Props {
    spec: CareerSpec;
    icons: IconsState;
    build: (spec: CareerSpec, icons: IconsState) => Promise<PreparedBuild>;
    building: boolean;
}

function validate(spec: CareerSpec): string | null {
    if (!spec.name.trim()) {
        return "Career name is required";
    }
    if (spec.levels.length === 0) {
        return "Add at least one level";
    }
    return null;
}

export function BuildButton({ spec, icons, build, building }: Props): React.ReactElement {
    async function handleBuild(): Promise<void> {
        const err = validate(spec);
        if (err) {
            toast.error(err);
            return;
        }
        try {
            const result = await build(spec, icons);
            downloadBytes(result.bytes, `${result.internalName}.package`);
            toast.success(`Built ${result.internalName}`, {
                description: `GUID ${formatGuid(result.guid)} · ${(result.bytes.length / 1024).toFixed(0)} KB`,
            });
        } catch (e) {
            toast.error("Build failed", { description: e instanceof Error ? e.message : String(e) });
        }
    }

    return (
        <Button
            size="lg"
            onClick={() => void handleBuild()}
            disabled={building}
            className="w-full font-bold tracking-wide"
        >
            {building ? (
                <>
                    <Loader2Icon className="size-5 animate-spin" />
                    Building…
                </>
            ) : (
                <>
                    <DownloadIcon className="size-5" />
                    Build & download .package
                </>
            )}
        </Button>
    );
}
