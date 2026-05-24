"use client";

import { CircleHelpIcon } from "lucide-react";
import type * as React from "react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";

/* Small inline (?) icon that, on hover/focus, surfaces a tooltip. Place next
   to any label or piece of UI whose meaning is non-obvious — gives the user a
   visible affordance that help exists. align="start" keeps the tooltip
   anchored to the trigger's left edge so wide content doesn't get pushed off
   to the viewport corner by Radix's collision avoidance. */
export function HelpHint({ tip }: { tip: React.ReactNode }): React.ReactElement {
    return (
        <Tooltip>
            <TooltipTrigger asChild>
                <button
                    type="button"
                    aria-label="More info"
                    className="inline-flex shrink-0 items-center justify-center rounded-full text-s2-navy-700 hover:text-s2-navy-900 focus-visible:outline-2 focus-visible:outline-s2-plumbob"
                >
                    <CircleHelpIcon className="size-4" />
                </button>
            </TooltipTrigger>
            <TooltipContent side="top" align="start" sideOffset={6} collisionPadding={12} className="max-w-xs">
                {tip}
            </TooltipContent>
        </Tooltip>
    );
}

interface NumberFieldProps {
    id: string;
    label: string;
    value: number | undefined;
    onValueChange: (v: number | undefined) => void;
    placeholder?: string;
    min?: number;
    max?: number;
    step?: number;
    className?: string;
}

export function NumberField({
    id,
    label,
    value,
    onValueChange,
    placeholder,
    min,
    max,
    step,
    className,
}: NumberFieldProps): React.ReactElement {
    return (
        <div className={`grid gap-1 ${className ?? ""}`}>
            <Label htmlFor={id} className="text-xs">
                {label}
            </Label>
            <Input
                id={id}
                type="number"
                value={value ?? ""}
                placeholder={placeholder}
                min={min}
                max={max}
                step={step}
                onChange={(e) => {
                    const v = e.target.value;
                    if (v === "") {
                        onValueChange(undefined);
                        return;
                    }
                    const n = Number(v);
                    onValueChange(Number.isNaN(n) ? undefined : n);
                }}
            />
        </div>
    );
}
