/* GUID picker — port of sims2_pick_guid.py:pick().
 *
 * EA's 32-bit OBJD GUID space holds ~11,600 known IDs out of 4 billion, so a
 * random pick almost never collides. `loadKnownGuids` parses the bundled
 * known_guids.json (a `number[]` of EA GUIDs) into a Set for O(1) lookup.
 */

export function loadKnownGuids(json: number[]): Set<number> {
    return new Set(json);
}

export function pickGuid(known: Set<number>): number {
    const buf = new Uint32Array(1);
    // Guaranteed to terminate: known set is ~12k entries out of 2^32.
    while (true) {
        crypto.getRandomValues(buf);
        const g = buf[0];
        if (g !== undefined && g !== 0 && !known.has(g)) {
            return g;
        }
    }
}

export function formatGuid(g: number): string {
    return `0x${g.toString(16).toUpperCase().padStart(8, "0")}`;
}

/* Accepts either "0xDEADBEEF", "deadbeef", or a number; returns a 32-bit uint. */
export function parseGuid(raw: string | number | undefined): number | undefined {
    if (raw === undefined || raw === null) {
        return undefined;
    }
    if (typeof raw === "number") {
        return raw >>> 0;
    }
    const trimmed = raw.trim();
    if (trimmed.length === 0) {
        return undefined;
    }
    const parsed =
        trimmed.startsWith("0x") || trimmed.startsWith("0X")
            ? Number.parseInt(trimmed.slice(2), 16)
            : Number.parseInt(trimmed, 16);
    if (Number.isNaN(parsed)) {
        return undefined;
    }
    return parsed >>> 0;
}
