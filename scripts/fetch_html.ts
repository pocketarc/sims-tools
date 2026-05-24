import { chromium } from "playwright-extra";
import stealth from "puppeteer-extra-plugin-stealth";
import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

const STATE_FILE = join(homedir(), ".url2md", "state.json");

const url = process.argv[2];
if (!url) {
    console.error("Usage: bun fetch_html.ts <url>");
    process.exit(1);
}

const stealthPlugin = stealth();
stealthPlugin.enabledEvasions.delete("iframe.contentWindow");
stealthPlugin.enabledEvasions.delete("media.codecs");
chromium.use(stealthPlugin);

const browser = await chromium.launch({
    headless: true,
    args: ["--disable-blink-features=AutomationControlled", "--no-sandbox"],
});

const context = await browser.newContext({
    ...(existsSync(STATE_FILE) ? { storageState: STATE_FILE } : {}),
    userAgent:
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
});

const page = await context.newPage();

await page.goto(url, { waitUntil: "domcontentloaded", timeout: 30000 });
await page.waitForLoadState("load", { timeout: 5000 }).catch(() => {});
await page.waitForTimeout(3000);

const html = await page.content();
process.stdout.write(html);

await browser.close();
