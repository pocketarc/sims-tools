"use client";

import { ChevronDownIcon } from "lucide-react";
import { useEffect, useId, useRef, useState } from "react";
import { Input } from "@/components/ui/input";
import { asset } from "@/lib/basePath";
import { cn } from "@/lib/utils";

export interface HexOption {
    /** The hex value to write into the spec, e.g. "0x0C85AE14". */
    value: string;
    /** Short, human-readable name shown in bold. */
    label: string;
    /** Optional second line (provenance, notes). */
    note?: string;
    /** Optional WebP thumbnail rendered inline beside the option. */
    thumbnail?: string;
    /** Optional GLB URL — consumed by OutfitPreview, ignored by the combobox. */
    glb?: string;
}

interface Props {
    id?: string;
    value: string | undefined;
    onChange: (next: string | undefined) => void;
    options: readonly HexOption[];
    placeholder?: string;
    /** Aria-label or aria-labelledby fallback if no surrounding `<Label>`. */
    "aria-label"?: string;
}

/**
 * Hex GUID input + filterable dropdown of curated suggestions. Free-typed
 * values are kept; suggestions match against both label and hex value.
 */
export function HexCombobox({
    id,
    value,
    onChange,
    options,
    placeholder,
    "aria-label": ariaLabel,
}: Props): React.ReactElement {
    const autoId = useId();
    const inputId = id ?? `hex-combobox-${autoId}`;
    const [open, setOpen] = useState(false);
    const [highlight, setHighlight] = useState(0);
    const wrapRef = useRef<HTMLDivElement>(null);
    const listRef = useRef<HTMLDivElement>(null);

    const query = value ?? "";

    // Filter against both label and hex. Empty query → show everything.
    const q = query.trim().toLowerCase();
    const filtered =
        q.length === 0
            ? options
            : options.filter((o) => o.label.toLowerCase().includes(q) || o.value.toLowerCase().includes(q));

    // Click-outside closes the dropdown.
    useEffect(() => {
        function onDocDown(e: MouseEvent): void {
            if (!wrapRef.current?.contains(e.target as Node)) {
                setOpen(false);
            }
        }
        document.addEventListener("mousedown", onDocDown);
        return () => document.removeEventListener("mousedown", onDocDown);
    }, []);

    // Keep highlight in range as the filter shrinks.
    useEffect(() => {
        if (highlight >= filtered.length) {
            setHighlight(0);
        }
    }, [filtered.length, highlight]);

    function pick(opt: HexOption): void {
        onChange(opt.value);
        setOpen(false);
    }

    function onKey(e: React.KeyboardEvent<HTMLInputElement>): void {
        if (e.key === "ArrowDown") {
            e.preventDefault();
            setOpen(true);
            setHighlight((h) => Math.min(h + 1, Math.max(0, filtered.length - 1)));
        } else if (e.key === "ArrowUp") {
            e.preventDefault();
            setHighlight((h) => Math.max(h - 1, 0));
        } else if (e.key === "Enter" && open && filtered.length > 0) {
            const choice = filtered[highlight];
            if (choice) {
                e.preventDefault();
                pick(choice);
            }
        } else if (e.key === "Escape") {
            setOpen(false);
        }
    }

    return (
        <div ref={wrapRef} className="relative">
            <div className="relative">
                <Input
                    id={inputId}
                    aria-label={ariaLabel}
                    aria-autocomplete="list"
                    aria-expanded={open}
                    aria-controls={`${inputId}-listbox`}
                    role="combobox"
                    placeholder={placeholder}
                    className="font-mono pr-9"
                    value={query}
                    onChange={(e) => {
                        onChange(e.target.value || undefined);
                        setOpen(true);
                        setHighlight(0);
                    }}
                    onFocus={() => setOpen(true)}
                    onKeyDown={onKey}
                />
                <button
                    type="button"
                    aria-label={open ? "Close suggestions" : "Show suggestions"}
                    onClick={() => {
                        setOpen((o) => !o);
                        wrapRef.current?.querySelector("input")?.focus();
                    }}
                    className="absolute right-1.5 top-1/2 -translate-y-1/2 flex size-7 items-center justify-center rounded-sm text-s2-navy-800 hover:bg-s2-navy-800/10"
                >
                    <ChevronDownIcon className={cn("size-4 transition-transform", open && "rotate-180")} />
                </button>
            </div>

            {open && filtered.length > 0 && (
                <div
                    ref={listRef}
                    id={`${inputId}-listbox`}
                    role="listbox"
                    className="absolute z-50 mt-1 w-full max-h-72 overflow-auto rounded-md border-2 border-s2-navy-800 bg-s2-lilac-200 shadow-[0_4px_12px_rgba(0,10,92,0.35)]"
                >
                    {filtered.map((opt, i) => {
                        const active = i === highlight;
                        return (
                            <button
                                key={opt.value}
                                type="button"
                                role="option"
                                aria-selected={active}
                                onMouseDown={(e) => {
                                    e.preventDefault(); // keep input focused
                                    pick(opt);
                                }}
                                onMouseEnter={() => setHighlight(i)}
                                className={cn(
                                    "flex w-full items-center gap-2 text-left px-3 py-2 border-b border-s2-navy-700/30 last:border-b-0",
                                    active ? "bg-s2-lilac-300" : "hover:bg-s2-lilac-300",
                                )}
                            >
                                {opt.thumbnail ? (
                                    <img
                                        src={asset(opt.thumbnail)}
                                        alt=""
                                        className="size-9 shrink-0 rounded-sm border border-s2-navy-800/30 object-cover"
                                        loading="lazy"
                                    />
                                ) : null}
                                <div className="min-w-0 flex-1">
                                    <div className="font-bold text-s2-navy-900 leading-tight">{opt.label}</div>
                                    <div className="font-mono text-xs text-s2-navy-700 truncate">
                                        {opt.value}
                                        {opt.note ? (
                                            <span className="ml-2 font-sans not-italic">· {opt.note}</span>
                                        ) : null}
                                    </div>
                                </div>
                            </button>
                        );
                    })}
                </div>
            )}
        </div>
    );
}
