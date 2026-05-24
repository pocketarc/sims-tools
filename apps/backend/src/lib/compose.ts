import { writeFile } from "node:fs/promises";
import { join } from "node:path";
import { runMagick } from "./magick.js";

/** Composite an icon PNG centred on top of the frame template. */
export async function composeFramed(opts: {
    framePath: string;
    iconPath: string;
    outPath: string;
}): Promise<void> {
    const result = await runMagick([
        opts.framePath,
        opts.iconPath,
        "-gravity", "center",
        "-compose", "over",
        "-composite",
        `PNG32:${opts.outPath}`,
    ]);
    if (!result.ok) throw new Error(`composeFramed failed: ${result.error}`);
}

/**
 * Stamp the paw on the bottom-right of `basePath`. To keep the paw visually
 * distinct from the underlying navy icon, the base's alpha is first cleared
 * along a 2px-dilated paw outline (transparent "moat") before the paw is
 * composited on top.
 *
 * `pawScale` is the paw side length in destination pixels (the asset is
 * scaled to fit roughly that bounding box).
 */
export async function stampPaw(opts: {
    basePath: string;
    pawSvgPath: string;
    outPath: string;
    pawScale: number;
    canvasWidth: number;
    canvasHeight: number;
    xOffset?: number;
    yOffset?: number;
    dilatePx?: number;
    workDir: string;
}): Promise<void> {
    const dilate = opts.dilatePx ?? Math.max(1, Math.round(opts.pawScale / 12));
    const xOff = opts.xOffset ?? opts.canvasWidth - opts.pawScale - 1;
    const yOff = opts.yOffset ?? opts.canvasHeight - opts.pawScale - 1;

    const pawPng = join(opts.workDir, "_paw.png");
    const pawMask = join(opts.workDir, "_paw_mask.png");
    const keepMask = join(opts.workDir, "_keep_mask.png");
    const cutBase = join(opts.workDir, "_cut_base.png");

    // 1. Rasterise paw at target size.
    await mustOk(runMagick([
        "-background", "none",
        opts.pawSvgPath,
        "-resize", `${opts.pawScale}x${opts.pawScale}`,
        `PNG32:${pawPng}`,
    ]), "rasterise paw");

    // 2. Build dilated alpha mask of the paw (white where paw will sit).
    await mustOk(runMagick([
        pawPng,
        "-alpha", "extract",
        "-morphology", "Dilate", `Disk:${dilate}`,
        pawMask,
    ]), "dilate paw mask");

    // 3. Place mask on a canvas-sized black background, then negate to a "keep" mask.
    await mustOk(runMagick([
        "-size", `${opts.canvasWidth}x${opts.canvasHeight}`,
        "xc:black",
        pawMask,
        "-geometry", `+${xOff}+${yOff}`,
        "-composite",
        "-negate",
        keepMask,
    ]), "build keep mask");

    // 4. Multiply base's alpha by the keep mask (so paw region goes transparent).
    await mustOk(runMagick([
        opts.basePath,
        "(",
        "+clone", "-alpha", "extract",
        keepMask,
        "-compose", "multiply", "-composite",
        ")",
        "-alpha", "off",
        "-compose", "CopyOpacity",
        "-composite",
        `PNG32:${cutBase}`,
    ]), "cut paw shape from base alpha");

    // 5. Composite the paw on top.
    await mustOk(runMagick([
        cutBase,
        pawPng,
        "-geometry", `+${xOff}+${yOff}`,
        "-composite",
        `PNG32:${opts.outPath}`,
    ]), "composite paw");
}

/**
 * Build the four-slot banner. `iconForSlot` is called once per slot (0-3) to
 * produce the icon PNG that will be placed in that slot. Returns the final
 * banner PNG path.
 *
 * Each slot is 30px wide; icon is placed at (+3+1) within the slot. Banner is
 * 120 wide × `height` tall (27 for adult, 31 for pet).
 */
export async function composeBanner(opts: {
    slotIconPaths: [string, string, string, string];
    outPath: string;
    height: number;
}): Promise<void> {
    // Slot images are 28 wide; each logical slot is 30 wide. Place at +1 of each
    // logical slot so the icon centre lands on the logical slot centre (14.5).
    const args: string[] = ["-size", `120x${opts.height}`, "xc:none"];
    for (let i = 0; i < 4; i++) {
        args.push(opts.slotIconPaths[i] as string, "-geometry", `+${1 + i * 30}+1`, "-composite");
    }
    args.push(`PNG32:${opts.outPath}`);
    const result = await runMagick(args);
    if (!result.ok) throw new Error(`composeBanner failed: ${result.error}`);
}

/**
 * Render the standard SVG into a single banner slot icon with the slot's
 * colour treatment.
 *
 * - "outline" → icon at 60% alpha, no disc.
 * - Other slots → coloured disc behind the navy icon.
 *
 * Slot canvas is `slotWidth` × `slotHeight` (e.g. 28×26 for adult, 28×30 for pet).
 */
export async function buildSlotIcon(opts: {
    standardSvgPath: string;
    slotWidth: number;
    slotHeight: number;
    treatment: SlotTreatment;
    outPath: string;
    workDir: string;
    slotIndex: number;
}): Promise<void> {
    const iconPng = join(opts.workDir, `_slot${opts.slotIndex}_icon.png`);
    // Render the icon, then trim transparent padding from the SVG viewBox so the
    // VISIBLE content lands centred in the slot (not just the viewBox).
    await mustOk(runMagick([
        "-background", "none",
        opts.standardSvgPath,
        "-resize", `${opts.slotWidth}x${opts.slotHeight}`,
        "-trim", "+repage",
        "-gravity", "center",
        "-extent", `${opts.slotWidth}x${opts.slotHeight}`,
        `PNG32:${iconPng}`,
    ]), "render slot icon");

    if (opts.treatment.kind === "outline") {
        // Fade alpha.
        await mustOk(runMagick([
            iconPng,
            "-channel", "A", "-evaluate", "multiply", "0.6", "+channel",
            `PNG32:${opts.outPath}`,
        ]), "fade outline");
        return;
    }

    if (opts.treatment.outlineColor) {
        // Recolour the icon to a different outline (e.g. dark green for the green slot).
        await mustOk(runMagick([
            iconPng,
            "-fill", opts.treatment.outlineColor,
            "-colorize", "100",
            `PNG32:${iconPng}`,
        ]), "recolour outline");
    }

    // Build the disc as an SVG so we get subpixel-centred anti-aliasing
    // regardless of the canvas parity.
    const cxSvg = (opts.slotWidth - 1) / 2;
    const cySvg = (opts.slotHeight - 1) / 2;
    const radius = Math.min(opts.slotWidth, opts.slotHeight) / 2;
    const discSvgPath = join(opts.workDir, `_slot${opts.slotIndex}_disc.svg`);
    const discPng = join(opts.workDir, `_slot${opts.slotIndex}_disc.png`);
    const discSvg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${opts.slotWidth} ${opts.slotHeight}" width="${opts.slotWidth}" height="${opts.slotHeight}"><ellipse cx="${cxSvg}" cy="${cySvg}" rx="${radius}" ry="${radius}" fill="${opts.treatment.fillColor}"/></svg>`;
    await writeFile(discSvgPath, discSvg, "utf-8");
    await mustOk(runMagick([
        "-background", "none",
        discSvgPath,
        `PNG32:${discPng}`,
    ]), "render disc svg");

    await mustOk(runMagick([
        discPng,
        iconPng,
        "-gravity", "center",
        "-compose", "over",
        "-composite",
        `PNG32:${opts.outPath}`,
    ]), "compose disc + icon");
}

export type SlotTreatment =
    | { kind: "outline" }
    | { kind: "filled"; fillColor: string; outlineColor?: string };

async function mustOk(p: Promise<{ ok: true } | { ok: false; error: string }>, what: string): Promise<void> {
    const r = await p;
    if (!r.ok) throw new Error(`${what}: ${r.error}`);
}
