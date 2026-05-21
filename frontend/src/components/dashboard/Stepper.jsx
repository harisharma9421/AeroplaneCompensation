import { motion } from "framer-motion";
import { Check } from "lucide-react";
import { cn } from "@/lib/cn";

export default function Stepper({ steps, current }) {
  return (
    <div className="mx-auto flex w-full max-w-3xl items-center gap-3">
      {steps.map((label, i) => {
        const done   = i < current;
        const active = i === current;
        return (
          <div key={label} className="flex flex-1 items-center gap-3">
            <div className="flex flex-col items-center">
              <motion.div
                initial={false}
                animate={{
                  scale:   active ? 1.05 : 1,
                  boxShadow: active ? "0 0 0 6px hsl(var(--primary)/0.15)" : "0 0 0 0 transparent",
                }}
                transition={{ type: "spring", stiffness: 280, damping: 22 }}
                className={cn(
                  "grid h-9 w-9 place-items-center rounded-full border text-xs font-semibold transition-colors",
                  done    && "border-primary bg-primary text-primary-foreground",
                  active  && "border-primary bg-primary/20 text-primary",
                  !done && !active && "border-white/15 bg-white/5 text-muted-foreground",
                )}
              >
                {done ? <Check className="h-4 w-4" /> : i + 1}
              </motion.div>
              <div className={cn(
                "mt-2 text-[11px] font-medium tracking-wide transition-colors",
                active ? "text-foreground" : "text-muted-foreground"
              )}>
                {label}
              </div>
            </div>
            {i < steps.length - 1 && (
              <div className="relative mb-6 h-0.5 flex-1 overflow-hidden rounded-full bg-white/10">
                <motion.div
                  initial={false}
                  animate={{ width: done ? "100%" : "0%" }}
                  transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
                  className="absolute inset-y-0 left-0 bg-gradient-to-r from-primary to-secondary"
                />
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
