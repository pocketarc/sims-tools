"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { asset } from "@/lib/basePath";
import type { BuildInput } from "@/lib/sims2/career";
import { loadKnownGuids } from "@/lib/sims2/guid";
import type { CareerSpec, IconRole } from "@/lib/sims2/spec";
import type { WorkerResponse } from "@/workers/buildPackage.worker";

export type IconSource = File | { url: string };
export type IconsState = Partial<Record<IconRole, IconSource>>;

/* Cache the heavyweight assets so the second build is instant. */
let knownGuidsPromise: Promise<Set<number>> | null = null;
const templateCache = new Map<string, Promise<ArrayBuffer>>();

function templatePath(ageRange: CareerSpec["age_range"]): string {
    const slug = ageRange === "Pet" ? "pet" : ageRange === "Adult" ? "adult" : "teen_elder";
    return asset(`/sims2/templates/${slug}.package`);
}

async function fetchTemplate(ageRange: CareerSpec["age_range"]): Promise<ArrayBuffer> {
    const url = templatePath(ageRange);
    const cached = templateCache.get(url);
    if (cached) {
        return cached;
    }
    const promise = fetch(url).then((r) => {
        if (!r.ok) {
            throw new Error(`Failed to fetch template ${url}: HTTP ${r.status}`);
        }
        return r.arrayBuffer();
    });
    templateCache.set(url, promise);
    return promise;
}

async function fetchKnownGuids(): Promise<Set<number>> {
    if (knownGuidsPromise) {
        return knownGuidsPromise;
    }
    knownGuidsPromise = fetch(asset("/sims2/known_guids.json"))
        .then((r) => {
            if (!r.ok) {
                throw new Error(`Failed to fetch known_guids.json: HTTP ${r.status}`);
            }
            return r.json() as Promise<number[]>;
        })
        .then((arr) => loadKnownGuids(arr));
    return knownGuidsPromise;
}

async function resolveIcons(icons: IconsState): Promise<Partial<Record<IconRole, Uint8Array>>> {
    const entries = Object.entries(icons) as [IconRole, IconSource | undefined][];
    const out: Partial<Record<IconRole, Uint8Array>> = {};
    await Promise.all(
        entries.map(async ([role, src]) => {
            if (!src) {
                return;
            }
            if (src instanceof File) {
                const buf = await src.arrayBuffer();
                out[role] = new Uint8Array(buf);
                return;
            }
            const r = await fetch(src.url);
            if (!r.ok) {
                throw new Error(`Failed to fetch icon ${role} from ${src.url}: HTTP ${r.status}`);
            }
            out[role] = new Uint8Array(await r.arrayBuffer());
        }),
    );
    return out;
}

export interface PreparedBuild {
    bytes: Uint8Array;
    internalName: string;
    guid: number;
}

interface BuildHook {
    /** Trigger a build. Returns the produced bytes + metadata. */
    build: (spec: CareerSpec, icons: IconsState) => Promise<PreparedBuild>;
    building: boolean;
    /** Eagerly warm the template + GUID caches. Call on mount so the first build feels instant. */
    preload: (ageRange: CareerSpec["age_range"]) => void;
}

export function usePackageBuilder(): BuildHook {
    const workerRef = useRef<Worker | null>(null);
    const [building, setBuilding] = useState(false);

    useEffect(() => {
        const worker = new Worker(new URL("../workers/buildPackage.worker.ts", import.meta.url), { type: "module" });
        workerRef.current = worker;
        return () => {
            worker.terminate();
            workerRef.current = null;
        };
    }, []);

    const build = useCallback(async (spec: CareerSpec, icons: IconsState): Promise<PreparedBuild> => {
        const worker = workerRef.current;
        if (!worker) {
            throw new Error("Build worker not initialised");
        }
        setBuilding(true);
        try {
            const [template, knownGuids, resolvedIcons] = await Promise.all([
                fetchTemplate(spec.age_range),
                fetchKnownGuids(),
                resolveIcons(icons),
            ]);

            const input: BuildInput = {
                spec,
                template,
                icons: resolvedIcons,
                knownGuids,
            };

            return await new Promise<PreparedBuild>((resolve, reject) => {
                const onMessage = (e: MessageEvent<WorkerResponse>) => {
                    worker.removeEventListener("message", onMessage);
                    worker.removeEventListener("error", onError);
                    if (e.data.type === "result") {
                        resolve({ bytes: e.data.bytes, internalName: e.data.internalName, guid: e.data.guid });
                    } else {
                        reject(new Error(e.data.message));
                    }
                };
                const onError = (e: ErrorEvent) => {
                    worker.removeEventListener("message", onMessage);
                    worker.removeEventListener("error", onError);
                    reject(new Error(e.message || "Worker error"));
                };
                worker.addEventListener("message", onMessage);
                worker.addEventListener("error", onError);
                worker.postMessage(input);
            });
        } finally {
            setBuilding(false);
        }
    }, []);

    const preload = useCallback((ageRange: CareerSpec["age_range"]) => {
        void fetchTemplate(ageRange);
        void fetchKnownGuids();
    }, []);

    return { build, building, preload };
}
