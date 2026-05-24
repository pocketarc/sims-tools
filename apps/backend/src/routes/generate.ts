import { Hono } from "hono";
import { z } from "zod";
import { readFile, writeFile, access } from "node:fs/promises";
import { join } from "node:path";
import { config } from "../config.js";
import { createWorkdir, cleanupWorkdir } from "../lib/workdir.js";
import { runVtracer } from "../lib/vtracer.js";
import { runClaude } from "../lib/claude.js";
import { renderSvgToPng, padToCanvas } from "../lib/render.js";
import { composeFramed, stampPaw, composeBanner, buildSlotIcon, type SlotTreatment } from "../lib/compose.js";

export const generateRoutes = new Hono();

const variantSchema = z.enum(["adult", "pet"]);

type FailStage = "upload" | "vtracer" | "claude" | "svg_missing" | "rasterise";

type GenerateSuccess = {
    ok: true;
    variant: "adult" | "pet";
    images: Record<string, string>;
    meta: { duration_ms: number; claude_session_id: string | null };
};

type GenerateFailure = {
    ok: false;
    error: string;
    stage: FailStage;
    details?: string;
};

// Colour palette (mirrors the guidelines doc).
const NAVY = "#050671";
const FRAME_INTERIOR = "#72A7DC";
const BANNER_LIGHTBLUE = "#AEBDFF";
const BANNER_GREEN = "#43FF32";
const BANNER_GREEN_OUTLINE = "#029232";
const BANNER_LIGHTERBLUE = "#CCD6FF";

const SLOT_TREATMENTS: SlotTreatment[] = [
    { kind: "outline" },
    { kind: "filled", fillColor: BANNER_LIGHTBLUE },
    { kind: "filled", fillColor: BANNER_GREEN, outlineColor: BANNER_GREEN_OUTLINE },
    { kind: "filled", fillColor: BANNER_LIGHTERBLUE },
];

generateRoutes.post("/api/generate", async (c) => {
    const startedAt = Date.now();
    const form = await c.req.formData();
    const sourceField = form.get("source");
    const variantField = form.get("variant");

    if (!(sourceField instanceof File)) {
        return c.json<GenerateFailure>({ ok: false, stage: "upload", error: "source file missing" }, 400);
    }
    const variantParse = variantSchema.safeParse(variantField);
    if (!variantParse.success) {
        return c.json<GenerateFailure>({ ok: false, stage: "upload", error: "variant must be 'adult' or 'pet'" }, 400);
    }
    const variant = variantParse.data;
    const isPet = variant === "pet";

    const workdir = await createWorkdir();

    try {
        // 1. Save upload.
        const sourceName = sourceField.name.toLowerCase();
        const inputIsSvg = sourceName.endsWith(".svg") || sourceField.type === "image/svg+xml";
        const buf = Buffer.from(await sourceField.arrayBuffer());
        if (inputIsSvg) {
            await writeFile(join(workdir, "source.svg"), buf);
        } else {
            const sourcePng = join(workdir, "source.png");
            await writeFile(sourcePng, buf);
            // 2. Vector trace the raster.
            const svgResult = await runVtracer(sourcePng, join(workdir, "source.svg"));
            if (!svgResult.ok) {
                return c.json<GenerateFailure>({ ok: false, stage: "vtracer", error: svgResult.error }, 500);
            }
        }

        // 3. Ask Claude to produce tiny.svg + standard.svg.
        const briefPath = join(config.briefsDir, `${variant}.md`);
        const brief = await readFile(briefPath, "utf-8");
        const claudeResult = await runClaude(brief, workdir);
        if (!claudeResult.ok) {
            return c.json<GenerateFailure>({
                ok: false, stage: "claude",
                error: claudeResult.error,
                details: claudeResult.stderr.slice(0, 2000),
            }, 500);
        }

        const tinySvg = join(workdir, "tiny.svg");
        const standardSvg = join(workdir, "standard.svg");
        for (const p of [tinySvg, standardSvg]) {
            try { await access(p); } catch {
                return c.json<GenerateFailure>({
                    ok: false, stage: "svg_missing",
                    error: `Claude did not produce ${p}`,
                }, 500);
            }
        }

        // 4. Backend-side rasterisation. All outputs go to workdir/<name>.png.
        const out = (n: string): string => join(workdir, `${n}.png`);

        // small_b: tiny.svg → 14×14 navy, optionally with paw stamp.
        await renderSvgToPng({ svgPath: tinySvg, outPath: out("_small_b_raw"), width: 14, height: 14, fillColor: NAVY });
        if (isPet) {
            await stampPaw({
                basePath: out("_small_b_raw"),
                pawSvgPath: join(config.assetsDir, "paw.svg"),
                outPath: out("small_b"),
                pawScale: 5,
                canvasWidth: 14,
                canvasHeight: 14,
                xOffset: 8,
                yOffset: 9,
                dilatePx: 1,
                workDir: workdir,
            });
        } else {
            await renderSvgToPng({ svgPath: tinySvg, outPath: out("small_b"), width: 14, height: 14, fillColor: NAVY });
        }

        // small_a: frame template + (small_b without paw) composited centred. For pet, stamp paw on top.
        const framePath = join(config.assetsDir, "frame_14.png");
        // Use the icon-only (no paw) as the centre piece, then optionally stamp paw on top.
        await composeFramed({ framePath, iconPath: out("_small_b_raw"), outPath: out("_small_a_raw") });
        if (isPet) {
            await stampPaw({
                basePath: out("_small_a_raw"),
                pawSvgPath: join(config.assetsDir, "paw.svg"),
                outPath: out("small_a"),
                pawScale: 5,
                canvasWidth: 14,
                canvasHeight: 14,
                xOffset: 8,
                yOffset: 9,
                dilatePx: 1,
                workDir: workdir,
            });
        } else {
            await renderSvgToPng({
                svgPath: tinySvg, outPath: out("_dummy"), width: 1, height: 1, fillColor: NAVY,
            }); // no-op placeholder so the unused-await pattern stays consistent
            // Just copy the framed PNG over.
            await padToCanvas({ inputPath: out("_small_a_raw"), outPath: out("small_a"), width: 14, height: 14 });
        }

        // medium: standard.svg → 36×36 navy, padded.
        await renderSvgToPng({ svgPath: standardSvg, outPath: out("_medium_raw"), width: 36, height: 36, fillColor: NAVY });
        if (isPet) {
            // First pad the raw to 36×36, then stamp paw.
            await padToCanvas({ inputPath: out("_medium_raw"), outPath: out("_medium_padded"), width: 36, height: 36 });
            await stampPaw({
                basePath: out("_medium_padded"),
                pawSvgPath: join(config.assetsDir, "paw.svg"),
                outPath: out("medium"),
                pawScale: 12,
                canvasWidth: 36,
                canvasHeight: 36,
                xOffset: 23,
                yOffset: 23,
                dilatePx: 2,
                workDir: workdir,
            });
        } else {
            await padToCanvas({ inputPath: out("_medium_raw"), outPath: out("medium"), width: 36, height: 36 });
        }

        // white (adult only): standard.svg → 24×24 silhouette in white.
        if (!isPet) {
            await renderSvgToPng({ svgPath: standardSvg, outPath: out("white"), width: 24, height: 24, fillColor: "#FFFFFF" });
        }

        // banner: 4 slots, 30 wide × 27 (adult) or 31 (pet) tall.
        const bannerHeight = isPet ? 31 : 27;
        const slotW = 28;
        const slotH = bannerHeight - 1; // 1px top padding
        const slotPaths: string[] = [];
        for (let i = 0; i < 4; i++) {
            const treatment = SLOT_TREATMENTS[i] as SlotTreatment;
            const rawSlot = out(`_slot${i}_raw`);
            await buildSlotIcon({
                standardSvgPath: standardSvg,
                slotWidth: slotW,
                slotHeight: slotH,
                treatment,
                outPath: rawSlot,
                workDir: workdir,
                slotIndex: i,
            });
            if (isPet) {
                const stamped = out(`_slot${i}`);
                await stampPaw({
                    basePath: rawSlot,
                    pawSvgPath: join(config.assetsDir, "paw.svg"),
                    outPath: stamped,
                    pawScale: 9,
                    canvasWidth: slotW,
                    canvasHeight: slotH,
                    xOffset: slotW - 9,
                    yOffset: slotH - 9,
                    dilatePx: 1,
                    workDir: workdir,
                });
                slotPaths.push(stamped);
            } else {
                slotPaths.push(rawSlot);
            }
        }
        await composeBanner({
            slotIconPaths: slotPaths as [string, string, string, string],
            outPath: out("banner"),
            height: bannerHeight,
        });

        // 5. Read outputs and base64-encode.
        const outputs = isPet
            ? ["small_a", "small_b", "medium", "banner"] as const
            : ["small_a", "small_b", "medium", "white", "banner"] as const;
        const images: Record<string, string> = {};
        for (const name of outputs) {
            const data = await readFile(join(workdir, `${name}.png`));
            images[name] = data.toString("base64");
        }

        return c.json<GenerateSuccess>({
            ok: true,
            variant,
            images,
            meta: {
                duration_ms: Date.now() - startedAt,
                claude_session_id: claudeResult.sessionId ?? null,
            },
        });
    } catch (err) {
        return c.json<GenerateFailure>({
            ok: false, stage: "rasterise",
            error: "post-processing failed",
            details: err instanceof Error ? err.message : String(err),
        }, 500);
    } finally {
        await cleanupWorkdir(workdir);
    }
});
