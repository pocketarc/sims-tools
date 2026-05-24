export function downloadBytes(bytes: Uint8Array, filename: string, mime = "application/octet-stream"): void {
    // BlobPart requires ArrayBuffer (not SharedArrayBuffer), so copy out a fresh
    // view rooted in an ArrayBuffer. Cheap — same underlying memory in practice.
    const blob = new Blob([bytes.slice().buffer], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}
