import * as React from "react";
import { cva } from "class-variance-authority";
import { cn } from "@/lib/cn";

const badgeVariants = cva(
  "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors",
  {
    variants: {
      variant: {
        default:     "border-transparent bg-primary/20 text-primary",
        secondary:   "border-transparent bg-secondary/20 text-secondary-foreground",
        success:     "border-emerald-500/30 bg-emerald-500/15 text-emerald-300",
        warning:     "border-amber-500/30 bg-amber-500/15 text-amber-300",
        destructive: "border-red-500/30 bg-red-500/15 text-red-300",
        outline:     "border-white/15 bg-white/5 text-foreground",
      },
    },
    defaultVariants: { variant: "default" },
  }
);

function Badge({ className, variant, ...props }) {
  return <div className={cn(badgeVariants({ variant }), className)} {...props} />;
}

export { Badge, badgeVariants };
