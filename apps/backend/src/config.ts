type Config = {
    port: number;
    claudeOauthToken: string;
    workRoot: string;
    guidelinesPath: string;
    briefsDir: string;
    assetsDir: string;
    claudeTimeoutMs: number;
    isProduction: boolean;
};

export const config: Config = {
    port: Number(process.env["PORT"] ?? 3001),
    claudeOauthToken: process.env["CLAUDE_CODE_OAUTH_TOKEN"] ?? "",
    workRoot: process.env["WORK_ROOT"] ?? "/tmp/sims2-work",
    guidelinesPath: process.env["GUIDELINES_PATH"] ?? "/app/guidelines/guidelines-for-image-generation.md",
    briefsDir: process.env["BRIEFS_DIR"] ?? "/app/briefs",
    assetsDir: process.env["ASSETS_DIR"] ?? "/app/assets",
    claudeTimeoutMs: Number(process.env["CLAUDE_TIMEOUT_MS"] ?? 15 * 60 * 1000),
    isProduction: process.env["NODE_ENV"] === "production",
};
