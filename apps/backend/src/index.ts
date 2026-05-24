import { serve } from "@hono/node-server";
import { Hono } from "hono";
import { cors } from "hono/cors";
import { config } from "./config.js";
import { generateRoutes } from "./routes/generate.js";

const app = new Hono();

app.use("*", cors());

app.get("/healthz", (c) => c.text("ok"));

app.route("/", generateRoutes);

app.onError((err, c) => {
    console.error("Unhandled error", err);
    return c.json({ ok: false, error: "Internal Server Error" }, 500);
});

serve({ fetch: app.fetch, port: config.port }, (info) => {
    console.log(`sims2 backend listening on port ${String(info.port)}`);
});
