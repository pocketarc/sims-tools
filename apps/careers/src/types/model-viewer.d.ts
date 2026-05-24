/* JSX declarations for @google/model-viewer's <model-viewer> custom element.
 *
 * The package ships full TypeScript types via its imperative API, but the
 * declarative JSX form needs an extra IntrinsicElements entry. We only declare
 * the attributes we actually use in OutfitPreview; widen as needed. */

import type React from "react";

declare module "react" {
    namespace JSX {
        interface IntrinsicElements {
            "model-viewer": React.DetailedHTMLProps<
                React.HTMLAttributes<HTMLElement> & {
                    src?: string;
                    alt?: string;
                    poster?: string;
                    "camera-controls"?: boolean | "";
                    "auto-rotate"?: boolean | "";
                    "auto-rotate-delay"?: number | string;
                    "rotation-per-second"?: string;
                    "shadow-intensity"?: number | string;
                    "shadow-softness"?: number | string;
                    exposure?: number | string;
                    "environment-image"?: string;
                    "interaction-prompt"?: "auto" | "when-focused" | "none";
                    "interaction-prompt-style"?: "basic" | "wiggle";
                    ar?: boolean | "";
                    "camera-orbit"?: string;
                    "min-camera-orbit"?: string;
                    "max-camera-orbit"?: string;
                    "field-of-view"?: string;
                    "tone-mapping"?: "neutral" | "aces" | "commerce" | "agx" | "linear" | "none";
                },
                HTMLElement
            >;
        }
    }
}
