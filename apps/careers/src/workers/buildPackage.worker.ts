/// <reference lib="webworker" />
import { buildCareer, type BuildInput } from "@/lib/sims2/career";

interface BuildResponse {
    type: "result";
    bytes: Uint8Array;
    internalName: string;
    guid: number;
}

interface ErrorResponse {
    type: "error";
    message: string;
}

export type WorkerResponse = BuildResponse | ErrorResponse;

self.addEventListener("message", (e: MessageEvent<BuildInput>) => {
    try {
        const result = buildCareer(e.data);
        const response: BuildResponse = {
            type: "result",
            bytes: result.bytes,
            internalName: result.internalName,
            guid: result.guid,
        };
        self.postMessage(response, { transfer: [result.bytes.buffer] });
    } catch (err) {
        const response: ErrorResponse = {
            type: "error",
            message: err instanceof Error ? err.message : String(err),
        };
        self.postMessage(response);
    }
});
