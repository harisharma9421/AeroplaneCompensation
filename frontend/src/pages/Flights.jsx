import { useState } from "react";
import { motion } from "framer-motion";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle, ArrowRight, CalendarDays, Clock, Plane, PlaneTakeoff, Search,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Card, CardContent } from "@/components/ui/card";
import PageTransition from "@/components/layout/PageTransition";
import GlassCard from "@/components/common/GlassCard";
import AirportInput from "@/components/flights/AirportInput";
import BookingSuccessDialog from "@/components/flights/BookingSuccessDialog";
import { bookFlight, getFlightsStatus, searchFlights } from "@/services/flightService";
import { useToast } from "@/hooks/useToast";
import { formatDuration } from "@/lib/utils";
import { cn } from "@/lib/cn";

const DOMESTIC_ROUTES = [
  { from: "DEL", to: "BOM", label: "Delhi → Mumbai" },
  { from: "DEL", to: "BLR", label: "Delhi → Bengaluru" },
  { from: "BOM", to: "GOI", label: "Mumbai → Goa" },
  { from: "BLR", to: "MAA", label: "Bengaluru → Chennai" },
  { from: "HYD", to: "DEL", label: "Hyderabad → Delhi" },
  { from: "CCU", to: "BOM", label: "Kolkata → Mumbai" },
  { from: "DEL", to: "IXC", label: "Delhi → Chandigarh" },
  { from: "MAA", to: "COK", label: "Chennai → Kochi" },
];

const INTERNATIONAL_FROM_INDIA = [
  { from: "DEL", to: "DXB", label: "Delhi → Dubai" },
  { from: "BOM", to: "SIN", label: "Mumbai → Singapore" },
  { from: "BLR", to: "LHR", label: "Bengaluru → London" },
  { from: "DEL", to: "BKK", label: "Delhi → Bangkok" },
  { from: "MAA", to: "CMB", label: "Chennai → Colombo" },
  { from: "DEL", to: "KTM", label: "Delhi → Kathmandu" },
];

export default function Flights() {
  const today = new Date().toISOString().slice(0, 10);
  const [from, setFrom] = useState("DEL");
  const [to, setTo] = useState("BOM");
  const [date, setDate] = useState(today);
  const [submitted, setSubmitted] = useState(null);
  const [ticket, setTicket] = useState(null);
  const [bookingOpen, setBookingOpen] = useState(false);
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const statusQuery = useQuery({
    queryKey: ["flights-status"],
    queryFn: getFlightsStatus,
    staleTime: 60_000,
  });

  const configured = statusQuery.data?.configured ?? false;
  const configuredProviders = statusQuery.data?.providers || [];

  const { data, isLoading, isFetching, isError, error, refetch } = useQuery({
    enabled: Boolean(submitted) && configured,
    queryKey: ["flights", submitted],
    queryFn: ({ signal }) => searchFlights({ ...submitted, signal }),
    staleTime: 2 * 60 * 1000,
    retry: 1,
  });

  const bookMutation = useMutation({
    mutationFn: bookFlight,
    onSuccess: (data) => {
      setTicket(data);
      setBookingOpen(true);
      queryClient.invalidateQueries({ queryKey: ["booking-history"] });
      toast({
        variant: "success",
        title: "Flight booked",
        description: `PNR ${data.pnr} — ${data.flight?.airlineName} ${data.flight?.flightNumber}`,
      });
    },
    onError: (err) => {
      const detail = err.data?.detail || err.response?.data?.detail || err.message;
      toast({
        variant: "destructive",
        title: "Booking failed",
        description: typeof detail === "string" ? detail : "Could not complete booking.",
      });
    },
  });

  const onSubmit = (e) => {
    e.preventDefault();
    setSubmitted({ from: from.toUpperCase(), to: to.toUpperCase(), date });
    setTicket(null);
  };

  const onBook = (flight) => {
    bookMutation.mutate({
      flight_id: flight.id,
      flight,
      passenger_name: "Demo Passenger",
      passenger_email: "demo.passenger@example.com",
      passenger_class: "economy",
      refundable: true,
    });
  };

  return (
    <PageTransition className="container py-10">
      <div className="mb-8">
        <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-widest text-muted-foreground">
          <PlaneTakeoff className="h-3.5 w-3.5" /> India flight booking
          <Badge variant="outline" className="normal-case">INR · DGCA market</Badge>
        </div>
        <h1 className="mt-1 text-3xl font-bold tracking-tight md:text-4xl">
          Search and book <span className="gradient-text">flights in India</span>
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-muted-foreground">
          Real flight data from free aviation APIs, local booking simulation, and ML compensation inference.
        </p>
      </div>

      {configured && (
        <GlassCard hover={false} className="mb-6 border-emerald-500/25 p-4 text-sm">
          <span className="text-muted-foreground">
            Free aviation providers active: <strong className="text-foreground">{configuredProviders.join(", ")}</strong>.
            Booking is simulated locally from the selected real flight snapshot.
          </span>
        </GlassCard>
      )}

      {!configured && !statusQuery.isLoading && (
        <GlassCard hover={false} className="mb-6 border-amber-500/30 p-5 text-sm">
          <div className="flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 shrink-0 text-amber-400" />
            <div>
              <div className="font-medium">Flight search unavailable</div>
              <p className="mt-1 text-muted-foreground">
                Add a free aviation API key in backend/.env, then restart the backend.
              </p>
            </div>
          </div>
        </GlassCard>
      )}

      <GlassCard hover={false} className="mb-8 p-6">
        <form onSubmit={onSubmit} className="grid gap-4 md:grid-cols-[1fr_1fr_1fr_auto]">
          <AirportInput label="From (India)" value={from} onChange={setFrom} placeholder="e.g. Delhi or DEL" />
          <AirportInput label="To" value={to} onChange={setTo} placeholder="e.g. Mumbai or BOM" />
          <div className="space-y-2">
            <Label>Date</Label>
            <div className="relative">
              <CalendarDays className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                type="date"
                className="pl-10"
                value={date}
                min={today}
                onChange={(e) => setDate(e.target.value)}
              />
            </div>
          </div>
          <div className="flex items-end">
            <Button type="submit" size="lg" className="w-full" disabled={!configured}>
              <Search className="h-4 w-4" /> Search
            </Button>
          </div>
        </form>

        <RouteChips title="Popular domestic" routes={DOMESTIC_ROUTES} from={from} to={to} setFrom={setFrom} setTo={setTo} />
        <RouteChips title="International from India" routes={INTERNATIONAL_FROM_INDIA} from={from} to={to} setFrom={setFrom} setTo={setTo} className="mt-3" />
      </GlassCard>

      <BookingSuccessDialog
        ticket={ticket}
        open={bookingOpen}
        onOpenChange={setBookingOpen}
      />

      {(isLoading || isFetching) && <FlightsSkeleton />}

      {isError && (
        <GlassCard hover={false} className="p-6 text-sm">
          <div className="flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-amber-400" />
            <div>
              <div className="font-medium">Flight search failed</div>
              <div className="text-muted-foreground">
                {error.response?.data?.detail || error.message}
              </div>
              <Button size="sm" variant="outline" className="mt-3" onClick={() => refetch()}>
                Retry
              </Button>
            </div>
          </div>
        </GlassCard>
      )}

      {!isLoading && !isError && data && (
        <motion.div
          initial="hidden"
          animate="visible"
          variants={{ hidden: {}, visible: { transition: { staggerChildren: 0.04 } } }}
          className="grid gap-3"
        >
          <p className="text-xs text-muted-foreground">
            {data.length} flight{data.length === 1 ? "" : "s"}
            {statusQuery.data?.provider ? ` · ${statusQuery.data.provider}` : ""}
            {" · INR"}
          </p>
          {data.map((f) => (
            <motion.div key={f.id} variants={{ hidden: { opacity: 0, y: 12 }, visible: { opacity: 1, y: 0 } }}>
              <FlightRow f={f} onBook={onBook} booking={bookMutation.isPending} />
            </motion.div>
          ))}
        </motion.div>
      )}
    </PageTransition>
  );
}

function RouteChips({ title, routes, from, to, setFrom, setTo, className }) {
  return (
    <div className={cn("mt-4", className)}>
      <div className="mb-2 text-[11px] font-medium uppercase tracking-wider text-muted-foreground">{title}</div>
      <div className="flex flex-wrap gap-2">
        {routes.map((route) => (
          <button
            key={route.label}
            type="button"
            className={cn(
              "rounded-full border border-white/10 px-3 py-1 text-xs text-muted-foreground transition-colors",
              "hover:border-primary/40 hover:text-foreground",
              from === route.from && to === route.to && "border-primary/50 text-foreground",
            )}
            onClick={() => {
              setFrom(route.from);
              setTo(route.to);
            }}
          >
            {route.label}
          </button>
        ))}
      </div>
    </div>
  );
}

function FlightRow({ f, onBook, booking }) {
  const dep = new Date(f.departure.time);
  const arr = new Date(f.arrival.time);
  const fmt = (d) => d.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
  const depLabel = f.departure.airportName
    ? `${f.departure.airport} · ${f.departure.airportName}`
    : f.departure.airport;
  const arrLabel = f.arrival.airportName
    ? `${f.arrival.airport} · ${f.arrival.airportName}`
    : f.arrival.airport;

  return (
    <Card className="transition-all hover:-translate-y-0.5 hover:border-primary/40 hover:shadow-glow">
      <CardContent className="grid grid-cols-[auto_1fr_auto] items-center gap-6 p-5 md:grid-cols-[auto_1fr_1fr_1fr_auto]">
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-primary/25 to-secondary/15">
            <Plane className="h-5 w-5 text-primary" />
          </div>
          <div>
            <div className="text-sm font-semibold leading-tight">{f.airlineName}</div>
            <div className="text-xs text-muted-foreground">{f.flightNumber}</div>
            {f.domestic != null && (
              <Badge variant="secondary" className="mt-1 text-[10px]">
                {f.domestic ? "Domestic" : "International"}
              </Badge>
            )}
          </div>
        </div>
        <div>
          <div className="text-2xl font-bold tracking-tight tabular-nums">{fmt(dep)}</div>
          <div className="text-xs text-muted-foreground">{depLabel}</div>
        </div>
        <div className="flex flex-col items-center text-muted-foreground">
          <div className="text-[11px] uppercase">{formatDuration(f.durationMinutes)}</div>
          <div className="my-1 flex w-full items-center">
            <span className="h-px flex-1 bg-white/20" />
            <ArrowRight className="mx-2 h-3.5 w-3.5" />
            <span className="h-px flex-1 bg-white/20" />
          </div>
          <div className="text-[11px]">
            {f.stops === 0 ? "Non-stop" : `${f.stops} stop${f.stops > 1 ? "s" : ""}`}
          </div>
        </div>
        <div className="text-right md:text-left">
          <div className="text-2xl font-bold tracking-tight tabular-nums">{fmt(arr)}</div>
          <div className="text-xs text-muted-foreground">{arrLabel}</div>
        </div>
        <div className="col-span-3 text-right md:col-span-1 md:block">
          {f.price != null && (
            <Badge variant="outline">
              INR {Math.round(f.price).toLocaleString("en-IN")}
            </Badge>
          )}
          <Button
            size="sm"
            className="mt-2 w-full md:w-auto"
            onClick={() => onBook(f)}
            disabled={booking}
          >
            {booking ? "Booking…" : "Book"}
          </Button>
          <div className="mt-1 flex items-center justify-end gap-1 text-[11px] text-muted-foreground">
            <Clock className="h-3 w-3" />
            {f.provider || f.source || "free aviation API"}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

function FlightsSkeleton() {
  return (
    <div className="grid gap-3">
      {Array.from({ length: 4 }).map((_, i) => (
        <Card key={i} className="p-5">
          <div className="grid grid-cols-[auto_1fr_1fr_1fr_auto] items-center gap-6">
            <Skeleton className="h-10 w-10 rounded-xl" />
            <Skeleton className="h-8 w-24" />
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-24" />
            <Skeleton className="h-6 w-20" />
          </div>
        </Card>
      ))}
    </div>
  );
}
