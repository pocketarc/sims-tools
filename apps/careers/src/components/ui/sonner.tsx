"use client";

import { CircleCheckIcon, InfoIcon, Loader2Icon, OctagonXIcon, TriangleAlertIcon } from "lucide-react";
import { Toaster as Sonner, type ToasterProps } from "sonner";

/* Sims 2 in-game notification look:
 *   [ navy icon panel ][ tan speech-bubble body ][ × close button ]
 * One outer lilac envelope with a navy stroke. The three inner panels are
 * built by overriding sonner's per-slot classNames; closeButton repositioned
 * inline (sonner positions it absolute by default). */
const Toaster = ({ ...props }: ToasterProps) => {
    return (
        <Sonner
            theme="light"
            className="toaster group"
            position="top-right"
            closeButton
            icons={{
                success: <CircleCheckIcon className="size-5" />,
                info: <InfoIcon className="size-5" />,
                warning: <TriangleAlertIcon className="size-5" />,
                error: <OctagonXIcon className="size-5" />,
                loading: <Loader2Icon className="size-5 animate-spin" />,
            }}
            toastOptions={{
                unstyled: true,
                classNames: {
                    toast: [
                        // Outer envelope: lilac chrome, navy stroke, drop shadow.
                        "group/s2-toast relative flex w-[380px] items-stretch gap-0 overflow-hidden p-0",
                        "rounded-2xl border-2 border-s2-navy-800 bg-s2-lilac-400",
                        "shadow-[0_4px_12px_rgba(0,10,92,0.4)] font-sans",
                    ].join(" "),
                    // Navy icon panel on the left.
                    icon: [
                        "flex shrink-0 items-center justify-center self-stretch px-3",
                        "bg-s2-navy-800 text-s2-lilac-100 [&_svg]:size-5 m-0",
                    ].join(" "),
                    // Tan speech-bubble body in the middle.
                    content: [
                        "flex-1 self-stretch flex flex-col justify-center gap-0.5",
                        "bg-s2-tan-bg px-3 py-2 border-x-2 border-s2-navy-800",
                    ].join(" "),
                    title: "text-s2-navy-900 font-bold leading-tight",
                    description: "!text-s2-tan-text font-semibold leading-snug",
                    // Close button: pushed to the visual right (DOM order has it first,
                    // hence order-last). Small lilac square with navy stroke.
                    closeButton: [
                        "!static !translate-x-0 !translate-y-0 order-last self-center shrink-0",
                        "!size-7 !rounded-md !border-2 !border-s2-navy-800 !bg-s2-lilac-200 !text-s2-navy-900",
                        "!mx-2 !p-0 hover:!bg-s2-lilac-300 [&_svg]:size-4",
                    ].join(" "),
                    actionButton: "!bg-s2-navy-800 !text-s2-lilac-100 !rounded-md !px-2 !py-1 !text-sm !font-bold",
                    cancelButton: "!bg-s2-lilac-200 !text-s2-navy-900 !rounded-md !px-2 !py-1 !text-sm !font-semibold",
                },
            }}
            {...props}
        />
    );
};

export { Toaster };
