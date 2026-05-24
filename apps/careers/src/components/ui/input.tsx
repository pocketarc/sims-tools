import type * as React from "react";

import { cn } from "@/lib/utils";

function Input({ className, type, ...props }: React.ComponentProps<"input">) {
    return (
        <input
            type={type}
            data-slot="input"
            className={cn(
                "h-10 w-full min-w-0 rounded-md border-2 border-s2-navy-800 bg-s2-lilac-200 px-3 py-1 text-base text-s2-navy-900 transition-[color,box-shadow] outline-none selection:bg-s2-navy-800 selection:text-s2-lilac-100 file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-sm file:font-semibold file:text-s2-navy-900 placeholder:text-s2-navy-700/60 disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-50",
                "focus-visible:border-s2-plumbob focus-visible:ring-2 focus-visible:ring-s2-plumbob/40",
                "aria-invalid:border-s2-red aria-invalid:ring-2 aria-invalid:ring-s2-red/30",
                className,
            )}
            {...props}
        />
    );
}

export { Input };
