import { spawn } from "node:child_process";

export type MagickResult = { ok: true } | { ok: false; error: string };

/**
 * Run `magick` with the given args. Stdout is captured but rarely needed;
 * outputs go to files.
 */
export function runMagick(args: string[]): Promise<MagickResult> {
    return new Promise((resolve) => {
        const proc = spawn("magick", args, { stdio: ["ignore", "pipe", "pipe"] });
        let stderr = "";
        proc.stderr.on("data", (chunk) => { stderr += String(chunk); });
        proc.on("error", (err) => {
            resolve({ ok: false, error: `magick spawn failed: ${err.message}` });
        });
        proc.on("close", (code) => {
            if (code === 0) {
                resolve({ ok: true });
            } else {
                resolve({ ok: false, error: `magick exited ${String(code)}: ${stderr.slice(0, 500)}` });
            }
        });
    });
}
