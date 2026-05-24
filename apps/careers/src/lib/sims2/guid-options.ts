"use client";

import { useEffect, useState } from "react";
import type { HexOption } from "@/components/HexCombobox";
import { asset } from "@/lib/basePath";

interface GuidOptions {
    outfits: HexOption[];
    adultCareers: HexOption[];
}

const EMPTY: GuidOptions = { outfits: [], adultCareers: [] };

/* One in-flight fetch shared across every component that reads the options. */
let cache: Promise<GuidOptions> | null = null;

function load(): Promise<GuidOptions> {
    if (!cache) {
        cache = fetch(asset("/sims2/guid-options.json"))
            .then((r) => r.json() as Promise<{ outfits: HexOption[]; adult_careers: HexOption[] }>)
            .then((j) => ({ outfits: j.outfits ?? [], adultCareers: j.adult_careers ?? [] }))
            .catch(() => EMPTY);
    }
    return cache;
}

export function useGuidOptions(): GuidOptions {
    const [data, setData] = useState<GuidOptions>(EMPTY);
    useEffect(() => {
        let cancelled = false;
        void load().then((d) => {
            if (!cancelled) {
                setData(d);
            }
        });
        return () => {
            cancelled = true;
        };
    }, []);
    return data;
}
