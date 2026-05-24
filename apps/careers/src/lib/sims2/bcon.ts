/* BCON resource encode/decode.
 *
 * Wire layout: 64-byte name (filename slot) + uint8 count + uint8 flag + count × int16 LE.
 * Ported from sims2_make_career.py:285-297.
 */

const INT16_MIN = -32768;
const INT16_MAX = 32767;

export function parseBconValues(data: Uint8Array): number[] {
    const count = data[64];
    if (count === undefined) {
        return [];
    }
    const view = new DataView(data.buffer, data.byteOffset, data.byteLength);
    const out: number[] = [];
    for (let i = 0; i < count; i += 1) {
        out.push(view.getInt16(66 + i * 2, true));
    }
    return out;
}

/* Re-encode a BCON: keep the template's first 66 bytes (name + count + flag),
   replace the int16 payload with `values`. The count byte is updated to match. */
export function encodeBconWithValues(template: Uint8Array, values: number[]): Uint8Array {
    const out = new Uint8Array(66 + values.length * 2);
    out.set(template.subarray(0, 64), 0);
    out[64] = values.length;
    out[65] = template[65] ?? 0; // preserve the original flag byte
    const view = new DataView(out.buffer, out.byteOffset, out.byteLength);
    for (let i = 0; i < values.length; i += 1) {
        const v = values[i] ?? 0;
        if (v < INT16_MIN || v > INT16_MAX) {
            throw new RangeError(
                `BCON value ${v} at slot ${i} out of int16 range [${INT16_MIN}, ${INT16_MAX}]. ` +
                    "Chance-card money values can plausibly exceed this — clamp at the form layer.",
            );
        }
        view.setInt16(66 + i * 2, v, true);
    }
    return out;
}
