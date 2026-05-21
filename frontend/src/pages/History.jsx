import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { AlertTriangle, CalendarDays, History as HistoryIcon } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import PageTransition from "@/components/layout/PageTransition";
import GlassCard from "@/components/common/GlassCard";
import { getHistory } from "@/services/predictionService";
import { formatDate, formatINR } from "@/lib/utils";

export default function History() {
  const [from, setFrom] = useState("");
  const [to,   setTo]   = useState("");
  const [filter, setFilter] = useState("all");

  const { data, isLoading, isError, error, refetch } = useQuery({
    queryKey: ["history", { from, to }],
    queryFn:  () => getHistory({ from: from || undefined, to: to || undefined }),
    staleTime: 30_000,
  });

  const rows = useMemo(() => {
    const list = Array.isArray(data) ? data : [];
    if (filter === "eligible")   return list.filter((p) => p.eligibility);
    if (filter === "ineligible") return list.filter((p) => !p.eligibility);
    return list;
  }, [data, filter]);

  return (
    <PageTransition className="container py-10">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs uppercase tracking-widest text-muted-foreground">
            <HistoryIcon className="h-3.5 w-3.5" /> Your predictions
          </div>
          <h1 className="mt-1 text-3xl font-bold tracking-tight md:text-4xl">History</h1>
          <p className="mt-1 text-sm text-muted-foreground">All predictions tied to this account.</p>
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3 sm:items-end">
          <Field label="From">
            <div className="relative">
              <CalendarDays className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input type="date" className="pl-10" value={from} onChange={(e) => setFrom(e.target.value)} />
            </div>
          </Field>
          <Field label="To">
            <div className="relative">
              <CalendarDays className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input type="date" className="pl-10" value={to} onChange={(e) => setTo(e.target.value)} />
            </div>
          </Field>
          <Field label="Show">
            <Select value={filter} onValueChange={setFilter}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All</SelectItem>
                <SelectItem value="eligible">Eligible only</SelectItem>
                <SelectItem value="ineligible">Not eligible only</SelectItem>
              </SelectContent>
            </Select>
          </Field>
        </div>
      </div>

      {isLoading && <HistorySkeleton />}

      {isError && (
        <GlassCard hover={false} className="p-6 text-sm">
          <div className="flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-amber-400" />
            <div>
              <div className="font-medium">Couldn't load history</div>
              <div className="text-muted-foreground">{error.message}</div>
              <Button size="sm" variant="outline" className="mt-3" onClick={() => refetch()}>Retry</Button>
            </div>
          </div>
        </GlassCard>
      )}

      {!isLoading && !isError && rows.length === 0 && (
        <GlassCard hover={false} className="p-10 text-center">
          <div className="text-sm text-muted-foreground">No predictions yet for this filter.</div>
        </GlassCard>
      )}

      {!isLoading && !isError && rows.length > 0 && (
        <motion.div
          initial="hidden" animate="visible"
          variants={{ hidden: {}, visible: { transition: { staggerChildren: 0.03 } } }}
          className="grid gap-3"
        >
          {rows.map((p) => <HistoryRow key={p.id || p.timestamp} p={p} />)}
        </motion.div>
      )}
    </PageTransition>
  );
}

function Field({ label, children }) {
  return (
    <div className="space-y-2">
      <Label>{label}</Label>
      {children}
    </div>
  );
}

function HistoryRow({ p }) {
  const flight = p.flight_data || p.input || {};
  return (
    <motion.div variants={{ hidden: { opacity: 0, y: 12 }, visible: { opacity: 1, y: 0 } }}>
      <Card className="transition-all hover:-translate-y-0.5 hover:border-primary/40 hover:shadow-glow">
        <CardContent className="grid grid-cols-[1fr_auto_auto] items-center gap-6 p-5">
          <div>
            <div className="flex items-center gap-2">
              <Badge variant={p.eligibility ? "success" : "destructive"}>
                {p.eligibility ? "Eligible" : "Not eligible"}
              </Badge>
              <span className="text-sm font-medium">
                {flight.airline} · {flight.source_airport} → {flight.destination_airport}
              </span>
            </div>
            <div className="mt-1 text-xs text-muted-foreground">
              {flight.delay_minutes != null ? `${flight.delay_minutes} min delay · ${flight.delay_reason}` : "—"}
            </div>
            <div className="mt-1 text-[11px] text-muted-foreground">{formatDate(p.timestamp || p.created_at)}</div>
          </div>
          <div className="text-right">
            <div className="text-[10px] uppercase tracking-widest text-muted-foreground">Amount</div>
            <div className="text-lg font-semibold">{formatINR(p.predicted_amount ?? p.compensation_amount_inr ?? 0)}</div>
          </div>
          <div className="text-right">
            <div className="text-[10px] uppercase tracking-widest text-muted-foreground">Confidence</div>
            <div className="text-sm font-medium">{Math.round(((p.confidence ?? p.eligibility_probability) || 0) * 100)}%</div>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}

function HistorySkeleton() {
  return (
    <div className="grid gap-3">
      {Array.from({ length: 5 }).map((_, i) => (
        <Card key={i} className="p-5">
          <div className="grid grid-cols-[1fr_auto_auto] items-center gap-6">
            <div className="space-y-2">
              <Skeleton className="h-4 w-48" />
              <Skeleton className="h-3 w-64" />
              <Skeleton className="h-3 w-40" />
            </div>
            <Skeleton className="h-6 w-20" />
            <Skeleton className="h-6 w-16" />
          </div>
        </Card>
      ))}
    </div>
  );
}
