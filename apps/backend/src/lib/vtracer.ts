import { spawn } from "node:child_process";

export type VtracerResult = { ok: true } | { ok: false; error: string };

export function runVtracer(inputPath: string, outputPath: string): Promise<VtracerResult> {
    return new Promise((resolve) => {
        const proc = spawn("vtracer", [
            "--input", inputPath,
            "--output", outputPath,
            "--colormode", "binary",
            "--color_precision", "8",
            "--filter_speckle", "4",
            "--mode", "spline",
        ]);

        let stderr = "";
        proc.stderr.on("data", (chunk) => { stderr += String(chunk); });

        proc.on("error", (err) => {
            resolve({ ok: false, error: `vtracer spawn failed: ${err.message}` });
        });

        proc.on("close", (code) => {
            if (code === 0) {
                resolve({ ok: true });
            } else {
                resolve({ ok: false, error: `vtracer exited ${String(code)}: ${stderr}` });
            }
        });
    });
}
