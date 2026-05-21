import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { BadgeCheck, FileText, History, MessageSquareText, ShieldAlert, Sparkles, XCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import GlassCard from "@/components/common/GlassCard";
import AnimatedCounter from "@/components/common/AnimatedCounter";
import PageTransition from "@/components/layout/PageTransition";
import { askAssistant } from "@/services/chatService";
import { useToast } from "@/hooks/useToast";

export default function Result() {
  const nav = useNavigate();
  const { toast } = useToast();
  const [bundle, setBundle] = useState(null);
  const [explanation, setExplanation] = useState("");
  const [loadingExpl, setLoadingExpl] = useState(false);
  const explanationStarted = useRef(false);

  useEffect(() => {
    const raw = sessionStorage.getItem("skyclaim:lastResult");
    if (!raw) {
      nav("/dashboard", { replace: true });
      return;
    }
    try {
      setBundle(JSON.parse(raw));
    } catch {
      sessionStorage.removeItem("skyclaim:lastResult");
      nav("/dashboard", { replace: true });
    }
  }, [nav]);

  const confidence = useMemo(() => {
    if (!bundle) return 0;
    return Math.round((bundle.result?.confidence ?? bundle.result?.eligibility_probability ?? 0) * 100);
  }, [bundle]);

  const fetchExplanation = useCallback(async (question = "Why this outcome?") => {
    if (!bundle?.input) return;
    setLoadingExpl(true);
    try {
      const res = await askAssistant({ ...bundle.input, question });
      setExplanation(res?.explanation || "");
    } catch (err) {
      const msg = err.data?.detail || err.message || "Explanation unavailable";
      toast({ variant: "destructive", title: "Could not fetch explanation", description: String(msg) });
    } finally {
      setLoadingExpl(false);
    }
  }, [bundle, toast]);

  useEffect(() => {
    if (!bundle?.input || explanationStarted.current) return;
    explanationStarted.current = true;
    fetchExplanation();
  }, [bundle, fetchExplanation]);

  if (!bundle) return null;
  const { result, input } = bundle;
  const eligible = result.eligibility;

  return (
    <PageTransition className="container max-w-5xl py-10">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-widest text-muted-foreground">ML Prediction Result</div>
          <h1 className="mt-1 text-3xl font-bold tracking-tight">
            {eligible ? "The model predicts likely eligibility." : "The model predicts non-eligibility."}
          </h1>
        </div>
        <div className="flex gap-2">
          <Button variant="subtle" asChild>
            <Link to="/history"><History className="h-4 w-4" /> History</Link>
          </Button>
          <Button variant="outline" asChild>
            <Link to="/dashboard">New prediction</Link>
          </Button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <HeadlineCard eligible={eligible} amount={result.compensation_amount_inr} />
        <GlassCard className="p-6 lg:col-span-2">
          <div className="flex items-center justify-between gap-4">
            <div>
              <div className="text-xs uppercase tracking-widest text-muted-foreground">Model confidence</div>
              <div className="mt-1 text-3xl font-semibold"><AnimatedCounter value={confidence} suffix="%" /></div>
            </div>
            <Badge variant={confidence > 70 ? "success" : confidence > 40 ? "warning" : "destructive"}>
              p = {Number(result.eligibility_probability).toFixed(2)}
            </Badge>
          </div>
          <Progress value={confidence} className="mt-5" />
          <div className="mt-6 grid gap-4 sm:grid-cols-3">
            <Mini label="Raw model amount" value={`INR ${Math.round(result.raw_model_amount_inr).toLocaleString("en-IN")}`} />
            <Mini label="Range" value={result.compensation_range_category || "none"} />
            <Mini label="Model" value={result.model_used || "trained model"} />
          </div>
          <div className="mt-4 rounded-xl border border-white/10 bg-white/[0.03] p-3 text-xs text-muted-foreground">
            Trace ID: {result.prediction_trace_id}
          </div>
        </GlassCard>
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader className="flex flex-row items-start gap-3">
            <FileText className="mt-0.5 h-5 w-5 text-primary" />
            <div>
              <CardTitle>Explainable AI factors</CardTitle>
              <p className="text-xs text-muted-foreground">Top model contributors for this prediction.</p>
            </div>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {(result.feature_contributions?.length ? result.feature_contributions : []).map((factor) => (
                <li key={factor.feature} className="flex items-start gap-2 text-sm">
                  <BadgeCheck className="mt-0.5 h-4 w-4 text-primary" />
                  <span>
                    {factor.feature.replaceAll("_", " ")} {factor.direction} eligibility ({factor.contribution})
                  </span>
                </li>
              ))}
            </ul>
            <Separator className="my-4" />
            <div className="grid gap-2 text-sm">
              <Prob label="Eligible" value={result.prediction_probabilities?.eligible} />
              <Prob label="Not eligible" value={result.prediction_probabilities?.not_eligible} />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-start gap-3">
            <Sparkles className="mt-0.5 h-5 w-5 text-secondary" />
            <div>
              <CardTitle>AI explanation</CardTitle>
              <p className="text-xs text-muted-foreground">Natural-language summary of the ML output.</p>
            </div>
          </CardHeader>
          <CardContent>
            {loadingExpl ? (
              <ExplanationSkeleton />
            ) : (
              <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="whitespace-pre-wrap text-sm leading-relaxed text-foreground/90">
                {explanation || "-"}
              </motion.p>
            )}
            <div className="mt-4 flex flex-wrap gap-2">
              <Button size="sm" variant="subtle" onClick={() => fetchExplanation("What factors influenced the prediction?")}>Top factors?</Button>
              <Button size="sm" variant="subtle" onClick={() => fetchExplanation("How confident is this model output?")}>Confidence?</Button>
              <Button size="sm" asChild>
                <Link to="/chat"><MessageSquareText className="h-4 w-4" /> Open chat</Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>

      <GlassCard hover={false} className="mt-6 p-6">
        <div className="text-xs uppercase tracking-widest text-muted-foreground">Flight summary</div>
        <div className="mt-3 grid gap-4 sm:grid-cols-2 md:grid-cols-4">
          <Sum label="Airline" v={input.airline} />
          <Sum label="Route" v={`${input.source_airport} -> ${input.destination_airport}`} />
          <Sum label="Delay" v={`${input.delay_minutes} min`} />
          <Sum label="Reason" v={input.delay_reason} />
          <Sum label="Cancelled" v={input.cancellation ? "Yes" : "No"} />
          <Sum label="Distance" v={`${input.distance_km} km`} />
          <Sum label="Fare" v={`INR ${Number(input.ticket_price).toLocaleString("en-IN")}`} />
          <Sum label="Class" v={input.passenger_type} />
        </div>
      </GlassCard>
    </PageTransition>
  );
}

function HeadlineCard({ eligible, amount }) {
  const Icon = eligible ? BadgeCheck : XCircle;
  return (
    <motion.div initial={{ opacity: 0, scale: 0.96 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.45 }}>
      <GlassCard hover={false} className="relative overflow-hidden p-6">
        <div aria-hidden className={`absolute inset-0 ${eligible ? "bg-gradient-to-br from-emerald-500/15 to-primary/10" : "bg-gradient-to-br from-red-500/15 to-secondary/10"}`} />
        <div className="relative">
          <div className="flex items-center gap-2">
            <Icon className={`h-5 w-5 ${eligible ? "text-emerald-300" : "text-red-300"}`} />
            <Badge variant={eligible ? "success" : "destructive"}>{eligible ? "Eligible" : "Not eligible"}</Badge>
          </div>
          <div className="mt-5 text-xs uppercase tracking-widest text-muted-foreground">Estimated compensation</div>
          <div className="mt-1 text-5xl font-bold tracking-tight md:text-6xl">
            {eligible ? <AnimatedCounter value={amount} prefix="INR " /> : <span className="text-muted-foreground">INR 0</span>}
          </div>
          {!eligible && (
            <div className="mt-4 flex items-start gap-2 text-sm text-muted-foreground">
              <ShieldAlert className="mt-0.5 h-4 w-4" />
              <span>This is an advisory model output, not a legal determination.</span>
            </div>
          )}
        </div>
      </GlassCard>
    </motion.div>
  );
}

function Mini({ label, value }) {
  return (
    <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
      <div className="text-[10px] uppercase tracking-widest text-muted-foreground">{label}</div>
      <div className="mt-1 text-sm font-medium">{value}</div>
    </div>
  );
}

function Prob({ label, value = 0 }) {
  return (
    <div>
      <div className="flex justify-between text-xs">
        <span>{label}</span>
        <span>{Math.round(Number(value) * 100)}%</span>
      </div>
      <Progress value={Number(value) * 100} className="mt-1" />
    </div>
  );
}

function Sum({ label, v }) {
  return (
    <div>
      <div className="text-[11px] uppercase tracking-widest text-muted-foreground">{label}</div>
      <div className="mt-1 text-sm font-medium capitalize">{v}</div>
    </div>
  );
}

function ExplanationSkeleton() {
  return (
    <div className="space-y-2">
      <div className="skeleton h-4 w-5/6" />
      <div className="skeleton h-4 w-full" />
      <div className="skeleton h-4 w-4/6" />
      <div className="skeleton h-4 w-3/4" />
    </div>
  );
}
