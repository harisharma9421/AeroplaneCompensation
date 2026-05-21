import { BadgeIndianRupee, CalendarDays, Sun } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";

const TIMES  = ["morning", "afternoon", "evening", "night"];
const PAX    = ["economy", "premium_economy", "business", "first"];
const DAYS   = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];

export default function StepThree({ form, update }) {
  return (
    <div className="grid gap-5 md:grid-cols-2">
      <div className="space-y-2 md:col-span-2">
        <Label className="flex items-center gap-2">
          <BadgeIndianRupee className="h-3.5 w-3.5" /> Ticket price (₹)
        </Label>
        <Input type="number" min={0} value={form.ticket_price}
          onChange={(e) => update("ticket_price", Number(e.target.value))} />
      </div>

      <div className="space-y-2">
        <Label>Passenger type</Label>
        <Select value={form.passenger_type} onValueChange={(v) => update("passenger_type", v)}>
          <SelectTrigger><SelectValue /></SelectTrigger>
          <SelectContent>
            {PAX.map((p) => <SelectItem key={p} value={p}>{p.replaceAll("_"," ")}</SelectItem>)}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2">
        <Label className="flex items-center gap-2"><Sun className="h-3.5 w-3.5" /> Flight time</Label>
        <Select value={form.flight_time} onValueChange={(v) => update("flight_time", v)}>
          <SelectTrigger><SelectValue /></SelectTrigger>
          <SelectContent>
            {TIMES.map((t) => <SelectItem key={t} value={t}>{t}</SelectItem>)}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2 md:col-span-2">
        <Label className="flex items-center gap-2"><CalendarDays className="h-3.5 w-3.5" /> Day of week</Label>
        <div className="grid grid-cols-7 gap-2">
          {DAYS.map((d, i) => (
            <button
              key={d}
              type="button"
              onClick={() => update("day_of_week", i)}
              className={`rounded-lg border px-2 py-2 text-xs font-medium transition ${
                form.day_of_week === i
                  ? "border-primary/60 bg-primary/15 text-foreground"
                  : "border-white/10 bg-white/[0.03] text-muted-foreground hover:border-white/25"
              }`}
            >
              {d}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
