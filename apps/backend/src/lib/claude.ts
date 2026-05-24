import { spawn } from "node:child_process";
import { config } from "../config.js";

export type ClaudeResult =
    | { ok: true; sessionId: string | undefined; stdout: string }
    | { ok: false; error: string; stdout: string; stderr: string };

export function runClaude(brief: string, cwd: string): Promise<ClaudeResult> {
    return new Promise((resolve) => {
        const proc = spawn(
            "claude",
            [
                "-p", brief,
                "--output-format", "stream-json",
                "--verbose",
                "--allowedTools", "Read,Write,Edit,Bash",
                "--permission-mode", "acceptEdits",
            ],
            {
                cwd,
                env: { ...process.env, CLAUDE_CODE_OAUTH_TOKEN: config.claudeOauthToken },
                stdio: ["ignore", "pipe", "pipe"],
            },
        );

        let stdout = "";
        let stderr = "";
        const timeout = setTimeout(() => {
            proc.kill("SIGKILL");
        }, config.claudeTimeoutMs);

        proc.stdout.on("data", (chunk) => {
            const text = String(chunk);
            stdout += text;
            // Summarise each event in the backend log without dumping huge tool payloads.
            for (const line of text.split("\n")) {
                const trimmed = line.trim();
                if (!trimmed) continue;
                try {
                    const ev = JSON.parse(trimmed) as { type?: string; subtype?: string; message?: { content?: Array<{ type?: string; name?: string; input?: { command?: string; file_path?: string } }> } };
                    if (ev.type === "assistant" && ev.message?.content) {
                        for (const block of ev.message.content) {
                            if (block.type === "tool_use") {
                                const detail = block.input?.command ?? block.input?.file_path ?? "";
                                process.stdout.write(`[claude] tool ${block.name ?? "?"}: ${detail.slice(0, 120)}\n`);
                            }
                        }
                    } else if (ev.type && ev.type !== "user") {
                        process.stdout.write(`[claude] ${ev.type}${ev.subtype ? `/${ev.subtype}` : ""}\n`);
                    }
                } catch {
                    // ignore non-JSON noise
                }
            }
        });
        proc.stderr.on("data", (chunk) => {
            const text = String(chunk);
            stderr += text;
            process.stderr.write(`[claude:err] ${text}`);
        });

        proc.on("error", (err) => {
            clearTimeout(timeout);
            resolve({ ok: false, error: `claude spawn failed: ${err.message}`, stdout, stderr });
        });

        proc.on("close", (code) => {
            clearTimeout(timeout);
            if (code !== 0) {
                resolve({ ok: false, error: `claude exited ${String(code)}`, stdout, stderr });
                return;
            }
            let sessionId: string | undefined;
            // stream-json emits one JSON object per line. The session id appears in
            // the first "system" message at init.
            for (const line of stdout.split("\n")) {
                const trimmed = line.trim();
                if (!trimmed) continue;
                try {
                    const parsed: unknown = JSON.parse(trimmed);
                    if (typeof parsed === "object" && parsed !== null && "session_id" in parsed) {
                        const id = (parsed as { session_id: unknown }).session_id;
                        if (typeof id === "string") {
                            sessionId = id;
                            break;
                        }
                    }
                } catch {
                    // not JSON, skip
                }
            }
            resolve({ ok: true, sessionId, stdout });
        });
    });
}
