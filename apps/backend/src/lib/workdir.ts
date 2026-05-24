import { mkdtemp, rm, mkdir } from "node:fs/promises";
import { join } from "node:path";
import { config } from "../config.js";

export async function createWorkdir(): Promise<string> {
    await mkdir(config.workRoot, { recursive: true });
    return mkdtemp(join(config.workRoot, "job-"));
}

export async function cleanupWorkdir(path: string): Promise<void> {
    await rm(path, { recursive: true, force: true });
}
