import { CheckCircle2, Plane, Ticket } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { formatDuration } from "@/lib/utils";

function fmtTime(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("en-IN", {
    weekday: "short",
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function BookingSuccessDialog({ ticket, open, onOpenChange }) {
  if (!ticket) return null;

  const { flight, passenger, pnr, ticket_number: ticketNumber, booking_status: status } = ticket;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md sm:max-w-lg">
        <DialogHeader>
          <div className="mx-auto mb-2 grid h-14 w-14 place-items-center rounded-full bg-emerald-500/15 sm:mx-0">
            <CheckCircle2 className="h-8 w-8 text-emerald-400" />
          </div>
          <DialogTitle className="text-xl">Booking confirmed</DialogTitle>
          <DialogDescription>
            Your flight has been booked successfully. Save your PNR and ticket number below.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4 rounded-xl border border-white/10 bg-white/[0.03] p-4 text-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <Badge className="bg-emerald-500/20 text-emerald-300 hover:bg-emerald-500/20">
              {status || "confirmed"}
            </Badge>
            <span className="text-xs text-muted-foreground">SkyClaim · India</span>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <div className="text-[11px] uppercase tracking-wider text-muted-foreground">PNR</div>
              <div className="font-mono text-lg font-bold tracking-wide">{pnr}</div>
            </div>
            <div>
              <div className="text-[11px] uppercase tracking-wider text-muted-foreground">Ticket no.</div>
              <div className="font-mono text-sm font-semibold">{ticketNumber}</div>
            </div>
          </div>

          <div className="flex items-start gap-3 border-t border-white/10 pt-3">
            <div className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-primary/20">
              <Plane className="h-4 w-4 text-primary" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="font-semibold">
                {flight.airlineName} · {flight.flightNumber}
              </div>
              <div className="mt-1 text-muted-foreground">
                {flight.departure.airport}
                {flight.departure.airportName ? ` (${flight.departure.airportName})` : ""}
                {" → "}
                {flight.arrival.airport}
                {flight.arrival.airportName ? ` (${flight.arrival.airportName})` : ""}
              </div>
              <div className="mt-2 grid gap-1 text-xs text-muted-foreground sm:grid-cols-2">
                <span>Departs: {fmtTime(flight.departure.time)}</span>
                <span>Arrives: {fmtTime(flight.arrival.time)}</span>
              </div>
              {flight.durationMinutes != null && (
                <div className="mt-1 text-xs text-muted-foreground">
                  Duration: {formatDuration(flight.durationMinutes)}
                  {flight.stops != null && (
                    <> · {flight.stops === 0 ? "Non-stop" : `${flight.stops} stop(s)`}</>
                  )}
                </div>
              )}
            </div>
          </div>

          {flight.price != null && (
            <div className="flex items-center justify-between border-t border-white/10 pt-3">
              <span className="text-muted-foreground">Fare paid</span>
              <span className="font-semibold tabular-nums">
                INR {Math.round(flight.price).toLocaleString("en-IN")}
              </span>
            </div>
          )}

          {passenger && (
            <div className="flex items-center gap-2 border-t border-white/10 pt-3 text-xs text-muted-foreground">
              <Ticket className="h-3.5 w-3.5 shrink-0" />
              <span>
                {passenger.name} · {passenger.email} · {passenger.class || "economy"}
              </span>
            </div>
          )}
        </div>

        <DialogFooter className="gap-2 sm:gap-0">
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Close
          </Button>
          <Button onClick={() => onOpenChange(false)}>Done</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
