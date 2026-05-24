/* DBPF (Sims 2 .package) read/write, port of sims2_dbpf.py.
 *
 * The browser only ever sees pre-flattened templates (round-tripped through the
 * Python writer at build time), so this module skips QFS/RefPack decompression
 * entirely. If a package with a CompDIR is fed in, we throw rather than risking
 * silently-garbled resources.
 */

import { TYPE_COMPDIR } from "./constants";

const DBPF_MAGIC = [0x44, 0x42, 0x50, 0x46]; // "DBPF"

export interface Resource {
    type_id: number;
    group_id: number;
    instance_id: number;
    instance_hi: number;
    raw: Uint8Array;
}

export interface PackageHeader {
    major: number;
    minor: number;
    index_major: number;
    index_minor: number;
}

export interface Package {
    header: PackageHeader;
    resources: Resource[];
}

function toUint8(buf: ArrayBuffer | Uint8Array): Uint8Array {
    if (buf instanceof Uint8Array) {
        return buf;
    }
    return new Uint8Array(buf);
}

function asDataView(arr: Uint8Array): DataView {
    return new DataView(arr.buffer, arr.byteOffset, arr.byteLength);
}

export function readPackage(input: ArrayBuffer | Uint8Array): Package {
    const blob = toUint8(input);
    const view = asDataView(blob);

    for (let i = 0; i < 4; i += 1) {
        if (blob[i] !== DBPF_MAGIC[i]) {
            throw new Error("Not a DBPF file (magic bytes mismatch)");
        }
    }

    const header: PackageHeader = {
        major: view.getUint32(0x04, true),
        minor: view.getUint32(0x08, true),
        index_major: view.getUint32(0x20, true),
        index_minor: view.getUint32(0x3c, true),
    };
    const index_count = view.getUint32(0x24, true);
    const index_offset = view.getUint32(0x28, true);

    const entry_size = header.index_minor >= 2 ? 24 : 20;

    const resources: Resource[] = [];
    let sawCompdir = false;
    for (let i = 0; i < index_count; i += 1) {
        const off = index_offset + i * entry_size;
        const type_id = view.getUint32(off + 0, true);
        const group_id = view.getUint32(off + 4, true);
        const instance_id = view.getUint32(off + 8, true);
        let instance_hi = 0;
        let r_offset: number;
        let r_length: number;
        if (header.index_minor >= 2) {
            instance_hi = view.getUint32(off + 12, true);
            r_offset = view.getUint32(off + 16, true);
            r_length = view.getUint32(off + 20, true);
        } else {
            r_offset = view.getUint32(off + 12, true);
            r_length = view.getUint32(off + 16, true);
        }
        if (type_id === TYPE_COMPDIR) {
            sawCompdir = true;
            continue;
        }
        resources.push({
            type_id,
            group_id,
            instance_id,
            instance_hi,
            raw: blob.slice(r_offset, r_offset + r_length),
        });
    }

    if (sawCompdir) {
        throw new Error(
            "Package contains compressed resources (CompDIR present). Pre-flatten with scripts/flatten-templates.py before bundling.",
        );
    }

    return { header, resources };
}

/* Serialise a Package as DBPF v1.1 / index v7.2. All resources written uncompressed. */
export function writePackage(pkg: Package): Uint8Array {
    const HEADER_SIZE = 96;
    const ENTRY_SIZE = 24;

    // Body: every resource end-to-end, starting at byte 96.
    let bodySize = 0;
    for (const r of pkg.resources) {
        bodySize += r.raw.length;
    }

    const indexSize = pkg.resources.length * ENTRY_SIZE;
    const total = HEADER_SIZE + bodySize + indexSize;

    const out = new Uint8Array(total);
    const view = asDataView(out);

    // Magic + header
    for (let i = 0; i < 4; i += 1) {
        const byte = DBPF_MAGIC[i];
        if (byte !== undefined) {
            out[i] = byte;
        }
    }
    view.setUint32(0x04, 1, true); // major
    view.setUint32(0x08, 1, true); // minor
    view.setUint32(0x20, 7, true); // index major
    view.setUint32(0x3c, 2, true); // index minor (v7.2)

    // Write body, recording offsets as we go.
    type Entry = {
        type_id: number;
        group_id: number;
        instance_id: number;
        instance_hi: number;
        offset: number;
        length: number;
    };
    const entries: Entry[] = [];
    let cursor = HEADER_SIZE;
    for (const r of pkg.resources) {
        out.set(r.raw, cursor);
        entries.push({
            type_id: r.type_id,
            group_id: r.group_id,
            instance_id: r.instance_id,
            instance_hi: r.instance_hi,
            offset: cursor,
            length: r.raw.length,
        });
        cursor += r.raw.length;
    }

    const indexOffset = cursor;
    view.setUint32(0x24, entries.length, true);
    view.setUint32(0x28, indexOffset, true);
    view.setUint32(0x2c, indexSize, true);

    let idx = indexOffset;
    for (const e of entries) {
        view.setUint32(idx + 0, e.type_id, true);
        view.setUint32(idx + 4, e.group_id, true);
        view.setUint32(idx + 8, e.instance_id, true);
        view.setUint32(idx + 12, e.instance_hi, true);
        view.setUint32(idx + 16, e.offset, true);
        view.setUint32(idx + 20, e.length, true);
        idx += ENTRY_SIZE;
    }

    return out;
}

/* Linear-scan substring search inside a Uint8Array. Returns -1 if not found. */
export function indexOfBytes(haystack: Uint8Array, needle: Uint8Array, fromIndex = 0): number {
    if (needle.length === 0) {
        return fromIndex;
    }
    const end = haystack.length - needle.length;
    outer: for (let i = fromIndex; i <= end; i += 1) {
        for (let j = 0; j < needle.length; j += 1) {
            if (haystack[i + j] !== needle[j]) {
                continue outer;
            }
        }
        return i;
    }
    return -1;
}

export function findResource(pkg: Package, type_id: number, instance_id?: number): Resource | undefined {
    for (const r of pkg.resources) {
        if (r.type_id !== type_id) {
            continue;
        }
        if (instance_id === undefined || r.instance_id === instance_id) {
            return r;
        }
    }
    return undefined;
}

export function replaceResource(pkg: Package, type_id: number, instance_id: number, new_raw: Uint8Array): void {
    for (const r of pkg.resources) {
        if (r.type_id === type_id && r.instance_id === instance_id) {
            r.raw = new_raw;
            return;
        }
    }
    throw new Error(`Resource type=0x${type_id.toString(16)} inst=0x${instance_id.toString(16)} not found in package`);
}
