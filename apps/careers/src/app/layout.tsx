import type { Metadata } from "next";
import localFont from "next/font/local";
import type React from "react";
import { Toaster } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import "./globals.css";

/* Benguiat Gothic — the original Sims / Sims 2 UI typeface. Self-hosted under
 * src/app/fonts/ so it ships with the static export.
 *
 * Weight remap: Regular → 500 (Tailwind `font-medium`), Medium → 600 (`font-semibold`),
 * Heavy → 700 (`font-bold`). The Regular file is the body default; everything
 * below 500 (`font-light`, `font-normal`) falls back to it via browser
 * nearest-weight matching. */
const benguiat = localFont({
    src: [
        { path: "./fonts/BenguiatGothic-Regular.ttf", weight: "500", style: "normal" },
        { path: "./fonts/BenguiatGothic-Medium.ttf", weight: "600", style: "normal" },
        { path: "./fonts/BenguiatGothic-Heavy.ttf", weight: "700", style: "normal" },
    ],
    variable: "--font-benguiat",
    display: "swap",
});

export const metadata: Metadata = {
    title: "Sims 2 Career Builder",
    description: "Author Sims 2 career mods (.package files) in your browser. Fork an EA career and customise.",
};

// eslint-disable-next-line import/no-default-export -- required by Next.js root layout.
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
    return (
        <html lang="en" className={benguiat.variable}>
            <body className="min-h-screen antialiased">
                <TooltipProvider delayDuration={0} skipDelayDuration={0}>
                    {children}
                </TooltipProvider>
                <Toaster />
            </body>
        </html>
    );
}
