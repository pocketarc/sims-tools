import type * as React from "react";

import { cn } from "@/lib/utils";

function Textarea({ className, ...props }: React.ComponentProps<"textarea">) {
    return (
        <textarea
            data-slot="textarea"
            className={cn(
                "flex field-sizing-content min-h-16 w-full rounded-md border-2 border-s2-navy-800 bg-s2-lilac-200 px-3 py-2 text-base text-s2-navy-900 transition-[color,box-shadow] outline-none placeholder:text-s2-navy-700/60 focus-visible:border-s2-plumbob focus-visible:ring-2 focus-visible:ring-s2-plumbob/40 disabled:cursor-not-allowed disabled:opacity-50 aria-invalid:border-s2-red aria-invalid:ring-2 aria-invalid:ring-s2-red/30",
                className,
            )}
            {...props}
        />
    );
}

export { Textarea };
