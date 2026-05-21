import { Plane } from "lucide-react";
import { Label } from "@/components/ui/label";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { Input } from "@/components/ui/input";

const AIRLINES = [
  { code: "IndiGo",            emoji: "🟦" },
  { code: "Air India",         emoji: "🟥" },
  { code: "SpiceJet",          emoji: "🟧" },
  { code: "Vistara",           emoji: "🟪" },
  { code: "Akasa Air",         emoji: "🟧" },
  { code: "Air India Express", emoji: "🟫" },
  { code: "Star Air",          emoji: "⭐" },
];

const AIRPORTS = ["DEL","BOM","BLR","HYD","MAA","CCU","AMD","COK","PNQ","GOI","JAI","LKO","IXC","PAT","GAU","TRV","BBI","IXR","VTZ","IXM","SXR"];

export default function StepOne({ form, update }) {
  return (
    <div className="grid gap-5 md:grid-cols-2">
      <div className="md:col-span-2 space-y-2">
        <Label>Airline</Label>
        <Select value={form.airline} onValueChange={(v) => update("airline", v)}>
          <SelectTrigger>
            <SelectValue placeholder="Select airline" />
          </SelectTrigger>
          <SelectContent>
            {AIRLINES.map((a) => (
              <SelectItem key={a.code} value={a.code}>
                <span className="mr-2">{a.emoji}</span> {a.code}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2">
        <Label>From (IATA)</Label>
        <Select value={form.source_airport} onValueChange={(v) => update("source_airport", v)}>
          <SelectTrigger>
            <Plane className="mr-2 h-3.5 w-3.5 -rotate-45 text-primary" />
            <SelectValue placeholder="Origin" />
          </SelectTrigger>
          <SelectContent>
            {AIRPORTS.map((a) => <SelectItem key={a} value={a}>{a}</SelectItem>)}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2">
        <Label>To (IATA)</Label>
        <Select value={form.destination_airport} onValueChange={(v) => update("destination_airport", v)}>
          <SelectTrigger>
            <Plane className="mr-2 h-3.5 w-3.5 rotate-45 text-secondary" />
            <SelectValue placeholder="Destination" />
          </SelectTrigger>
          <SelectContent>
            {AIRPORTS.map((a) => <SelectItem key={a} value={a}>{a}</SelectItem>)}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2 md:col-span-2">
        <Label>Distance (km)</Label>
        <Input type="number" min={0} value={form.distance_km}
          onChange={(e) => update("distance_km", Number(e.target.value))} />
      </div>
    </div>
  );
}
