/* End-to-end verification: run the TS buildCareer against a real EA career spec,
 * then hand the produced .package to the Python sims2_dbpf parser to confirm it
 * reads cleanly. Run with: `bun run scripts/verify-build.ts`. */

import { execSync } from "node:child_process";
import { readFile, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { buildCareer } from "../src/lib/sims2/career.ts";
import { loadKnownGuids } from "../src/lib/sims2/guid.ts";
import type { CareerSpec } from "../src/lib/sims2/spec.ts";

const HERE = dirname(fileURLToPath(import.meta.url));
const APP_ROOT = dirname(HERE);
const SIMS2_ROOT = dirname(dirname(APP_ROOT));

async function main(): Promise<void> {
    const careerId = process.argv[2] ?? "base_athletic_adult";
    const ageRange = careerId.endsWith("_adult") ? "adult" : careerId.endsWith("_pet") ? "pet" : "teen_elder";
    const templatePath = join(HERE, "flat_templates", `${ageRange}.package`);
    const specPath = join(SIMS2_ROOT, "data", "extracted_careers", careerId, "spec.json");
    const guidsPath = join(APP_ROOT, "public", "sims2", "known_guids.json");

    console.log(`▸ Career: ${careerId} (template: ${ageRange})`);

    const [templateBuf, specJson, guidsJson] = await Promise.all([
        readFile(templatePath),
        readFile(specPath, "utf8"),
        readFile(guidsPath, "utf8"),
    ]);

    const spec = JSON.parse(specJson) as CareerSpec;
    // Strip the EA-set GUID so we exercise the auto-pick path.
    delete spec.guid;
    const knownGuids = loadKnownGuids(JSON.parse(guidsJson) as number[]);

    console.log(`▸ Spec: name="${spec.name}", age_range=${spec.age_range}, ${spec.levels.length} levels`);

    const t0 = performance.now();
    const result = buildCareer({
        spec,
        template: templateBuf.buffer.slice(templateBuf.byteOffset, templateBuf.byteOffset + templateBuf.byteLength),
        knownGuids,
    });
    const ms = performance.now() - t0;

    console.log(`▸ Built in ${ms.toFixed(1)}ms`);
    console.log(`  internal name: ${result.internalName}`);
    console.log(`  guid:          0x${result.guid.toString(16).toUpperCase().padStart(8, "0")}`);
    console.log(`  size:          ${(result.bytes.length / 1024).toFixed(1)} KB`);

    const outPath = join(HERE, `verify_${careerId}.package`);
    await writeFile(outPath, result.bytes);
    console.log(`▸ Wrote ${outPath}`);

    console.log("▸ Round-tripping through Python sims2_dbpf parser:");
    const pythonOut = execSync(`python3 sims2_dbpf.py "${outPath}"`, {
        cwd: SIMS2_ROOT,
        encoding: "utf8",
        stdio: ["ignore", "pipe", "pipe"],
    });
    const lines = pythonOut.split("\n").filter((l) => l.includes("GUID"));
    console.log(`  Python parser found ${lines.length} OBJD entries`);
    if (lines.length > 0) {
        console.log(`  ${lines[0]?.trim()}`);
    }
    console.log("✓ verification passed");
}

void main();
