/* When deployed under a non-root path (e.g., GitHub Pages /sims2-careers/),
 * NEXT_PUBLIC_BASE_PATH is set at build time and gets prefixed onto every
 * fetch. next.config.ts also picks this up for routing. */

const BASE_PATH = process.env["NEXT_PUBLIC_BASE_PATH"] ?? "";

export function asset(path: string): string {
    const normalised = path.startsWith("/") ? path : `/${path}`;
    return `${BASE_PATH}${normalised}`;
}
