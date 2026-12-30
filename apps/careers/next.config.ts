import type { NextConfig } from "next";

const basePath = process.env["NEXT_PUBLIC_BASE_PATH"] ?? "";

const nextConfig: NextConfig = {
    output: "export",
    images: {
        unoptimized: true,
    },
    basePath,
};

// eslint-disable-next-line import/no-default-export -- required by Next.js config.
export default nextConfig;
