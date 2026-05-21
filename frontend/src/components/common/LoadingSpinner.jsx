import { Loader2 } from "lucide-react";

export function LoadingSpinner({ label = "Loading…", size = 20 }) {
  return (
    <div className="flex items-center gap-3 text-sm text-muted-foreground">
      <Loader2 className="animate-spin" width={size} height={size} />
      <span>{label}</span>
    </div>
  );
}
