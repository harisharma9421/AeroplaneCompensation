import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva } from "class-variance-authority";
import { cn } from "@/lib/cn";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-lg text-sm font-medium ring-offset-background transition-all disabled:pointer-events-none disabled:opacity-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 [&_svg]:pointer-events-none [&_svg]:size-4 [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        default:
          "btn-glow bg-gradient-to-br from-primary to-secondary text-primary-foreground shadow-md hover:brightness-110 hover:scale-[1.02]",
        outline:
          "border border-white/15 bg-white/[0.03] text-foreground hover:bg-white/[0.08] hover:border-white/25",
        ghost:
          "hover:bg-white/[0.06] text-foreground",
        destructive:
          "bg-destructive text-destructive-foreground shadow hover:bg-destructive/90",
        link:
          "text-primary underline-offset-4 hover:underline",
        subtle:
          "bg-white/[0.04] border border-white/10 text-foreground hover:bg-white/[0.08]",
      },
      size: {
        default: "h-10 px-5 py-2",
        sm:      "h-9 rounded-md px-3",
        lg:      "h-12 rounded-xl px-7 text-base",
        icon:    "h-10 w-10",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  }
);

const Button = React.forwardRef(({ className, variant, size, asChild = false, ...props }, ref) => {
  const Comp = asChild ? Slot : "button";
  return <Comp ref={ref} className={cn(buttonVariants({ variant, size, className }))} {...props} />;
});
Button.displayName = "Button";

export { Button, buttonVariants };
