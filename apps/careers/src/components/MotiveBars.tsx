"use client";

import { cn } from "@/lib/utils";

/* Bare 10-segment LED bar — just the cells, no surrounding labels or chrome.
 * Click any cell to set the value to that position. Click the last lit cell
 * to clear it down. Range derived from a scan of all 51 EA careers: motive
 * deltas observed -450..+300, clamped symmetrically to ±300 so cell 5 (the
 * middle) is always value = 0. */

const SEGMENTS = 10;
const MIN = -300;
const MAX = 300;

function clampLit(value: number): number {
    const ratio = (value - MIN) / (MAX - MIN);
    const lit = Math.round(ratio * SEGMENTS);
    return Math.max(0, Math.min(SEGMENTS, lit));
}

function litToValue(lit: number): number {
    return Math.round((lit / SEGMENTS) * (MAX - MIN) + MIN);
}

interface Props {
    value: number;
    onSetValue: (newValue: number) => void;
    "aria-labelledby"?: string;
}

export function MotiveSegmentBar({ value, onSetValue, "aria-labelledby": ariaLabelledBy }: Props): React.ReactElement {
    const lit = clampLit(value);

    function clickSegment(i: number): void {
        // Click the last lit segment → clear it (lit = i). Else → fill up to and including i (lit = i + 1).
        const newLit = i === lit - 1 ? i : i + 1;
        onSetValue(litToValue(newLit));
    }

    /* Sign-driven colour: positive deltas (the motive goes up during the shift) light up green;
     * negative deltas (the motive drains during the shift) light up red; exact zero stays cyan. */
    const litClass =
        value > 0
            ? "bg-s2-plumbob shadow-[inset_0_-2px_0_var(--color-s2-green-deep)] hover:bg-s2-plumbob/80"
            : value < 0
              ? "bg-s2-red shadow-[inset_0_-2px_0_var(--color-s2-red-dark)] hover:bg-s2-red/80"
              : "bg-s2-cyan shadow-[inset_0_-2px_0_rgba(0,10,92,0.25)] hover:bg-s2-cyan/80";

    return (
        // eslint-disable-next-line jsx-a11y/prefer-tag-over-role -- fieldset would add default chrome we'd just have to reset; keeping div with role.
        <div className="flex items-center gap-[3px]" role="group" aria-labelledby={ariaLabelledBy}>
            {Array.from({ length: SEGMENTS }).map((_, i) => (
                <button
                    // eslint-disable-next-line react/no-array-index-key -- positional segments.
                    key={i}
                    type="button"
                    onClick={() => clickSegment(i)}
                    aria-label={`Set to ${i + 1} of ${SEGMENTS}`}
                    className={cn(
                        "h-[28px] w-[12px] rounded-[3px] border-2 border-s2-navy-800 transition-colors",
                        i < lit ? litClass : "bg-s2-lilac-100 hover:bg-s2-lilac-200",
                    )}
                />
            ))}
        </div>
    );
}
