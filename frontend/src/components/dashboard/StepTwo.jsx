import { motion } from "framer-motion";
import {
  Ban, CloudLightning, Clock, Radar,
  ShieldAlert, Wrench, UsersRound, Zap,
} from "lucide-react";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { cn } from "@/lib/cn";

const REASONS = [
  { id: "technical",   label: "Technical",   icon: Wrench,         tint: "bg-primary/20    text-primary" },
  { id: "weather",     label: "Weather",     icon: CloudLightning, tint: "bg-sky-500/20    text-sky-300" },
  { id: "crew",        label: "Crew",        icon: UsersRound,     tint: "bg-secondary/20  text-secondary-foreground" },
  { id: "atc",         label: "ATC",         icon: Radar,          tint: "bg-amber-500/20  text-amber-300" },
  { id: "security",    label: "Security",    icon: ShieldAlert,    tint: "bg-red-500/20    text-red-300" },
  { id: "operational", label: "Operational", icon: Zap,            tint: "bg-emerald-500/20 text-emerald-300" },
];

export default function StepTwo({ form, update }) {
  const cancelled = form.cancellation === 1;
  return (
    <div className="space-y-8">
      <div className="rounded-xl border border-white/10 bg-white/[0.03] p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Ban className="h-4 w-4 text-muted-foreground" />
            <Label className="mb-0">Flight cancelled?</Label>
          </div>
          <div className="flex rounded-full border border-white/10 bg-white/[0.04] p-1">
            {[0, 1].map((v) => (
              <button
                key={v}
                type="button"
                onClick={() => update("cancellation", v)}
                className={cn(
                  "relative rounded-full px-4 py-1 text-xs font-medium transition",
                  form.cancellation === v ? "text-foreground" : "text-muted-foreground"
                )}
              >
                {form.cancellation === v && (
                  <motion.span layoutId="cxl-pill"
                    className="absolute inset-0 rounded-full bg-gradient-to-r from-primary/70 to-secondary/70"
                  />
                )}
                <span className="relative">{v ? "Yes" : "No"}</span>
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <div className="flex items-baseline justify-between">
          <Label className="flex items-center gap-2"><Clock className="h-3.5 w-3.5" /> Delay (minutes)</Label>
          <motion.span
            key={form.delay_minutes}
            initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }}
            className="text-lg font-semibold"
          >
            {form.delay_minutes} <span className="text-xs font-normal text-muted-foreground">min</span>
          </motion.span>
        </div>
        <Slider
          value={[form.delay_minutes]}
          max={600} step={15}
          disabled={cancelled}
          onValueChange={([v]) => update("delay_minutes", v)}
        />
        <div className="flex justify-between text-[11px] text-muted-foreground">
          <span>0</span><span>2h</span><span>4h</span><span>6h</span><span>8h</span><span>10h</span>
        </div>
      </div>

      <div className="space-y-3">
        <Label>Delay / cancellation reason</Label>
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {REASONS.map((r) => {
            const active = form.delay_reason === r.id;
            return (
              <motion.button
                key={r.id}
                type="button"
                whileTap={{ scale: 0.96 }}
                onClick={() => update("delay_reason", r.id)}
                className={cn(
                  "flex items-center gap-2 rounded-xl border p-3 text-sm transition-all",
                  active
                    ? "border-primary/60 bg-primary/10 shadow-glow"
                    : "border-white/10 bg-white/[0.03] hover:border-white/25 hover:bg-white/[0.06]"
                )}
              >
                <span className={cn("grid h-8 w-8 place-items-center rounded-lg", r.tint)}>
                  <r.icon className="h-4 w-4" />
                </span>
                <span className="font-medium">{r.label}</span>
              </motion.button>
            );
          })}
        </div>
      </div>

      {cancelled && (
        <div className="space-y-2">
          <Label>Cancellation notice</Label>
          <Select
            value={String(form.cancellation_notice_hours)}
            onValueChange={(v) => update("cancellation_notice_hours", Number(v))}
          >
            <SelectTrigger>
              <SelectValue placeholder="Notice period" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="0">Announced at the airport</SelectItem>
              <SelectItem value="6">Within 6 hours</SelectItem>
              <SelectItem value="24">Less than 24 hours</SelectItem>
              <SelectItem value="48">1 – 2 days</SelectItem>
              <SelectItem value="168">Within 1 week</SelectItem>
              <SelectItem value="336">Within 2 weeks</SelectItem>
            </SelectContent>
          </Select>
        </div>
      )}
    </div>
  );
}
