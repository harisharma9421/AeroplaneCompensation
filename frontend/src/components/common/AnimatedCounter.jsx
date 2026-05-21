import { useCountUp } from "@/hooks/useCountUp";

export default function AnimatedCounter({ value, prefix = "", suffix = "", duration = 1400, className }) {
  const v = useCountUp(Number(value) || 0, duration);
  const formatted = Math.round(v).toLocaleString("en-IN");
  return (
    <span className={className} aria-live="polite">
      {prefix}{formatted}{suffix}
    </span>
  );
}
