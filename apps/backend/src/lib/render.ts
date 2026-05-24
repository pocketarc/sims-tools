import { runMagick } from "./magick.js";

/**
 * Rasterise an SVG to a PNG at exact pixel dimensions, optionally recoloured.
 * Output is always TrueColorAlpha (PNG32).
 *
 * @param fillColor Optional hex (`#RRGGBB`). When set, the entire opaque region
 *   is replaced with this colour (alpha preserved). Useful for the navy → white
 *   silhouette transform and for banner slot recolouring.
 */
export async function renderSvgToPng(opts: {
    svgPath: string;
    outPath: string;
    width: number;
    height: number;
    fillColor?: string;
}): Promise<void> {
    const args = [
        "-background", "none",
        opts.svgPath,
        "-resize", `${opts.width}x${opts.height}`,
    ];
    if (opts.fillColor) {
        args.push("-fill", opts.fillColor, "-colorize", "100");
    }
    args.push(`PNG32:${opts.outPath}`);
    const result = await runMagick(args);
    if (!result.ok) throw new Error(`renderSvgToPng failed: ${result.error}`);
}

/**
 * Pad a smaller PNG onto a centred transparent canvas of the given size.
 */
export async function padToCanvas(opts: {
    inputPath: string;
    outPath: string;
    width: number;
    height: number;
}): Promise<void> {
    const result = await runMagick([
        opts.inputPath,
        "-background", "none",
        "-gravity", "center",
        "-extent", `${opts.width}x${opts.height}`,
        `PNG32:${opts.outPath}`,
    ]);
    if (!result.ok) throw new Error(`padToCanvas failed: ${result.error}`);
}
