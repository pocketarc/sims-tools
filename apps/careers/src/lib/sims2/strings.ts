/* CTSS + STR# encoders, port of encode_ctss / encode_str_list from
 * sims2_make_career.py:264-282.
 *
 * Layout (verified empirically against EA careers):
 *   0x00..0x3F: 64-byte filename slot (zero-padded)
 *   0x40..0x41: format code uint16 = 0xFFFD
 *   0x42..0x43: entry count uint16
 *   then for each entry:
 *     uint8 language_id  (0x01 = EN-US)
 *     null-terminated UTF-8 primary string
 *     null-terminated UTF-8 placeholder ("Sims2 - Needs Translation - batch1")
 */

const encoder = new TextEncoder();
const decoder = new TextDecoder("utf-8");
const PLACEHOLDER = "Sims2 - Needs Translation - batch1";

const EN_US = 0x01;

/* Parse a CTSS/STR# resource into a per-language string list.
 *   offset 0x00: 64-byte filename, null-padded
 *   offset 0x40: format code uint16
 *   offset 0x42: total entry count uint16
 * For each entry:
 *   uint8 language_id  (0x01 = EN-US, 0x02 = EN-UK, …)
 *   null-terminated UTF-8 primary string
 *   null-terminated UTF-8 placeholder string (almost always unused) */
export function parseCtss(data: Uint8Array): Map<number, string[]> {
    const out = new Map<number, string[]>();
    if (data.length < 68) {
        return out;
    }
    const view = new DataView(data.buffer, data.byteOffset, data.byteLength);
    const count = view.getUint16(66, true);
    let pos = 68;
    function nullStr(): string | null {
        let end = pos;
        while (end < data.length && data[end] !== 0) {
            end += 1;
        }
        if (end === data.length) {
            return null;
        }
        const s = decoder.decode(data.subarray(pos, end));
        pos = end + 1;
        return s;
    }
    for (let i = 0; i < count; i += 1) {
        if (pos >= data.length) {
            break;
        }
        const lang = data[pos];
        if (lang === undefined) {
            break;
        }
        pos += 1;
        const primary = nullStr();
        if (primary === null) {
            break;
        }
        const _placeholder = nullStr();
        if (_placeholder === null) {
            break;
        }
        let bucket = out.get(lang);
        if (!bucket) {
            bucket = [];
            out.set(lang, bucket);
        }
        bucket.push(primary);
    }
    return out;
}

/* Return the EN-US strings, falling back to EN-UK if absent. */
export function englishStrings(parsed: Map<number, string[]>): string[] {
    return parsed.get(EN_US) ?? parsed.get(0x02) ?? [];
}

function concat(parts: Uint8Array[]): Uint8Array {
    let total = 0;
    for (const p of parts) {
        total += p.length;
    }
    const out = new Uint8Array(total);
    let off = 0;
    for (const p of parts) {
        out.set(p, off);
        off += p.length;
    }
    return out;
}

function utf8Bytes(s: string): Uint8Array {
    return encoder.encode(s);
}

function nullTerm(s: string): Uint8Array {
    return concat([utf8Bytes(s), new Uint8Array([0])]);
}

function header(count: number): Uint8Array {
    const head = new Uint8Array(68);
    const view = new DataView(head.buffer);
    view.setUint16(64, 0xfffd, true);
    view.setUint16(66, count, true);
    return head;
}

export function encodeCtss(name: string, description: string): Uint8Array {
    const placeholder = nullTerm(PLACEHOLDER);
    const parts: Uint8Array[] = [header(2)];
    for (const s of [name, description]) {
        parts.push(new Uint8Array([0x01]));
        parts.push(nullTerm(s));
        parts.push(placeholder);
    }
    return concat(parts);
}

export function encodeStrList(strings: string[]): Uint8Array {
    const parts: Uint8Array[] = [header(strings.length)];
    for (const s of strings) {
        parts.push(new Uint8Array([0x01]));
        parts.push(nullTerm(s));
        parts.push(new Uint8Array([0])); // empty placeholder (the second null-terminated string per entry)
    }
    return concat(parts);
}
