/* Bundle Sims 2 reference data into public/sims2/ so the static export carries it.
 *
 * Runs as `bun run prebuild` so the dev server and production build both have
 * fresh assets. Reads from ../../data/ (the Python toolkit's data dir) and
 * flat_templates/ (output of flatten-templates.py).
 *
 * Output layout:
 *   public/sims2/templates/{adult,teen_elder,pet}.package
 *   public/sims2/careers/<id>/{spec.json,medium.png,banner.png,small_a.png,small_b.png}
 *   public/sims2/careers-index.json       — array of { id, name, description, age_range, level_count, pack }
 *   public/sims2/known_guids.json          — number[] of EA OBJD GUIDs
 *   public/sims2/outfits/0x<GUID>.{glb,webp}  — extracted outfit meshes + thumbnails
 *                                              (built separately by sims2_extract_outfits.py;
 *                                               copied here if data/outfits/ exists)
 */

import { copyFile, mkdir, readdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const APP_ROOT = dirname(HERE);
const SIMS2_ROOT = dirname(dirname(APP_ROOT));
const DATA = join(SIMS2_ROOT, "data");
const FLAT_TEMPLATES = join(HERE, "flat_templates");
const OUT = join(APP_ROOT, "public", "sims2");

const ICON_FILES = ["medium.png", "banner.png", "small_a.png", "small_b.png", "white.png"];

interface CareerIndexEntry {
    id: string;
    name: string;
    description: string;
    age_range: string;
    level_count: number;
    pack: string;
    variant: string;
    has_icon: boolean;
}

const PACK_LABELS: Record<string, string> = {
    base: "Base Game",
    university: "University",
    nightlife: "Nightlife",
    ofb: "Open for Business",
    pets: "Pets",
    seasons: "Seasons",
    freetime: "FreeTime",
    apartment: "Apartment Life",
    ikea: "IKEA Home Stuff",
    mansion: "Mansion & Garden",
};

function parseId(id: string): { pack: string; variant: string; pack_label: string } {
    // e.g. "base_athletic_adult" → pack=base, variant=adult
    // "freetime_oceanography_teen_elder" → pack=freetime, variant=teen_elder
    const segments = id.split("_");
    const pack = segments[0] ?? "unknown";
    // Variant is the trailing 1-2 segments matching known age ranges.
    const tail2 = segments.slice(-2).join("_");
    let variant: string;
    if (tail2 === "teen_elder") {
        variant = "teen_elder";
    } else {
        variant = segments[segments.length - 1] ?? "unknown";
    }
    return { pack, variant, pack_label: PACK_LABELS[pack] ?? pack };
}

async function exists(p: string): Promise<boolean> {
    try {
        await stat(p);
        return true;
    } catch {
        return false;
    }
}

async function main(): Promise<void> {
    // Wipe and re-create the output dir so removed careers don't linger.
    await rm(OUT, { recursive: true, force: true });
    await mkdir(OUT, { recursive: true });

    // 1. Templates
    await mkdir(join(OUT, "templates"), { recursive: true });
    for (const name of ["adult", "teen_elder", "pet"]) {
        const src = join(FLAT_TEMPLATES, `${name}.package`);
        if (!(await exists(src))) {
            throw new Error(`Missing flattened template: ${src}. Run scripts/flatten-templates.py first.`);
        }
        await copyFile(src, join(OUT, "templates", `${name}.package`));
    }
    console.log("✓ copied 3 flattened templates");

    // 2. Extracted EA careers (skip the Halloween user-contrib career — not ours to ship).
    const careersDir = join(DATA, "extracted_careers");
    await mkdir(join(OUT, "careers"), { recursive: true });
    const ids = (await readdir(careersDir)).filter((id) => {
        if (id.startsWith(".")) {
            return false;
        }
        if (id.toLowerCase().includes("halloween")) {
            return false;
        }
        return true;
    });
    ids.sort();

    const index: CareerIndexEntry[] = [];
    // Provenance-tracked outfit GUIDs as we walk the specs. First-seen
    // career label becomes the option label; we tally usage for the note.
    const outfitFirstSeen = new Map<string, { career: string; level: number }>();
    const outfitCount = new Map<string, number>();
    // Adult-career GUIDs surface as upgrades_to options in the form.
    const adultCareers: Array<{ value: string; label: string }> = [];

    for (const id of ids) {
        const srcDir = join(careersDir, id);
        const specPath = join(srcDir, "spec.json");
        if (!(await exists(specPath))) {
            console.warn(`  skip ${id}: no spec.json`);
            continue;
        }
        const spec = JSON.parse(await readFile(specPath, "utf8")) as {
            name?: string;
            description?: string;
            age_range?: string;
            guid?: string;
            levels?: Array<{ description?: string; outfit_guid?: string; vehicle_guid?: string }>;
        };

        // EA shipped 27 careers with the literal placeholder "blank description"
        // in their CTSS description slot. Normalise to an empty string so the
        // form starts blank (rather than carrying the placeholder into the UI).
        if ((spec.description ?? "").trim() === "blank description") {
            spec.description = "";
        }

        const dstDir = join(OUT, "careers", id);
        await mkdir(dstDir, { recursive: true });
        await writeFile(join(dstDir, "spec.json"), JSON.stringify(spec, null, 2));
        let hasIcon = false;
        for (const icon of ICON_FILES) {
            const srcIcon = join(srcDir, icon);
            if (await exists(srcIcon)) {
                await copyFile(srcIcon, join(dstDir, icon));
                if (icon === "medium.png") {
                    hasIcon = true;
                }
            }
        }

        const { pack, variant, pack_label } = parseId(id);
        const ageRange = spec.age_range ?? variant;
        index.push({
            id,
            name: spec.name ?? id,
            description: spec.description ?? "",
            age_range: ageRange,
            level_count: Array.isArray(spec.levels) ? spec.levels.length : 0,
            pack,
            variant,
            has_icon: hasIcon,
        });
        void pack_label;

        // Harvest outfit GUIDs from every level.
        if (Array.isArray(spec.levels)) {
            for (let i = 0; i < spec.levels.length; i += 1) {
                const lvl = spec.levels[i];
                const og = lvl?.outfit_guid;
                if (typeof og === "string" && og.length > 0) {
                    const key = og.toUpperCase();
                    if (!outfitFirstSeen.has(key)) {
                        outfitFirstSeen.set(key, { career: spec.name ?? id, level: i + 1 });
                    }
                    outfitCount.set(key, (outfitCount.get(key) ?? 0) + 1);
                }
            }
        }

        // Adult careers feed the upgrades_to combobox (teen → adult job).
        if (ageRange === "Adult" && typeof spec.guid === "string" && spec.guid.length > 0) {
            adultCareers.push({ value: spec.guid.toUpperCase(), label: spec.name ?? id });
        }
    }
    console.log(`✓ copied ${index.length} EA career folders (skipped Halloween + dotfiles)`);

    // 3. careers-index.json
    await writeFile(join(OUT, "careers-index.json"), JSON.stringify(index, null, 2));
    console.log(`✓ wrote careers-index.json (${index.length} entries)`);

    // 4. known_guids.json — convert from hex-per-line text to a number[]
    const guidPath = join(DATA, "known_guids.txt");
    if (await exists(guidPath)) {
        const txt = await readFile(guidPath, "utf8");
        const guids = txt
            .split("\n")
            .map((s) => s.trim())
            .filter((s) => s.length > 0)
            .map((s) => Number.parseInt(s, 16));
        await writeFile(join(OUT, "known_guids.json"), JSON.stringify(guids));
        console.log(`✓ wrote known_guids.json (${guids.length} GUIDs)`);
    } else {
        console.warn(`  no known_guids.txt at ${guidPath}; skipping`);
    }

    // 5. Pack-label map for the UI grouping.
    await writeFile(join(OUT, "pack-labels.json"), JSON.stringify(PACK_LABELS, null, 2));
    console.log("✓ wrote pack-labels.json");

    // 6. Outfit GLB + WebP assets from the Python extractor (sims2_extract_outfits.py).
    // We copy what exists; missing files mean the user hasn't run the extractor yet and
    // the picker will fall back to GUID-only entries (no thumbnail, no preview button).
    const outfitsSrc = join(DATA, "outfits");
    const outfitsOut = join(OUT, "outfits");
    const outfitAssets = new Map<string, { glb: boolean; thumbnail: boolean }>();
    if (await exists(outfitsSrc)) {
        await mkdir(outfitsOut, { recursive: true });
        const entries = await readdir(outfitsSrc);
        for (const name of entries) {
            const m = /^(0x[0-9A-F]{8})\.(glb|webp)$/i.exec(name);
            if (!m) {
                continue;
            }
            const key = m[1].toUpperCase();
            const kind = m[2].toLowerCase();
            await copyFile(join(outfitsSrc, name), join(outfitsOut, name));
            const slot = outfitAssets.get(key) ?? { glb: false, thumbnail: false };
            if (kind === "glb") {
                slot.glb = true;
            } else if (kind === "webp") {
                slot.thumbnail = true;
            }
            outfitAssets.set(key, slot);
        }
        console.log(`✓ copied ${outfitAssets.size} outfit asset bundles to public/sims2/outfits/`);
    } else {
        console.log("  no data/outfits/ — outfit previews skipped (run sims2_extract_outfits.py to build them)");
    }

    // 7. guid-options.json — outfit + adult-career suggestion lists for the HexCombobox.
    const outfits = [...outfitFirstSeen.entries()]
        .map(([value, seen]) => {
            const assets = outfitAssets.get(value.toUpperCase());
            const base = `/sims2/outfits/${value.toLowerCase()}`;
            return {
                value,
                label: `${seen.career} L${seen.level}`,
                note: `${outfitCount.get(value) ?? 1} use${(outfitCount.get(value) ?? 1) === 1 ? "" : "s"}`,
                ...(assets?.thumbnail ? { thumbnail: `${base}.webp` } : {}),
                ...(assets?.glb ? { glb: `${base}.glb` } : {}),
            };
        })
        // Most-used outfits first; the long tail is rarely reached.
        .sort((a, b) => (outfitCount.get(b.value) ?? 0) - (outfitCount.get(a.value) ?? 0));
    adultCareers.sort((a, b) => a.label.localeCompare(b.label));
    await writeFile(join(OUT, "guid-options.json"), JSON.stringify({ outfits, adult_careers: adultCareers }, null, 2));
    const withThumb = outfits.filter((o) => "thumbnail" in o).length;
    console.log(
        `✓ wrote guid-options.json (${outfits.length} outfits, ${withThumb} with thumbnails, ${adultCareers.length} adult careers)`,
    );
}

void main();
