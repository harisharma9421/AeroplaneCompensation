import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight, BarChart3, Brain, Gauge, MessageSquareText, Plane, Sparkles, TicketCheck,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import GlassCard from "@/components/common/GlassCard";
import PageTransition from "@/components/layout/PageTransition";
import { fadeUp, stagger } from "@/animations/variants";

const FEATURES = [
  { icon: Plane, title: "Flight search", text: "India-focused routes, 45+ airports, INR pricing, and Indian carriers (IndiGo, Air India, SpiceJet, and more)." },
  { icon: TicketCheck, title: "Booking flow", text: "PNR generation, ticket creation, booking history, status tracking, delay and cancellation simulation." },
  { icon: Brain, title: "ML compensation engine", text: "Trained ensemble pipelines estimate eligibility, compensation range, amount, and confidence." },
  { icon: BarChart3, title: "Airline analytics", text: "Delay, cancellation, denied-boarding, route-risk, and compensation behavior dashboards." },
  { icon: Gauge, title: "Traceability", text: "Every prediction includes probabilities, feature vector, top factors, model name, and trace ID." },
  { icon: MessageSquareText, title: "AI explanation", text: "Plain-English explanations summarize the model result without applying hidden rule overrides." },
];

const STEPS = [
  { n: "01", t: "Search or simulate a flight", d: "Choose Indian domestic or international routes and generate a realistic flight option." },
  { n: "02", t: "Book and track", d: "Create a ticket, receive a PNR, and simulate delay or cancellation events." },
  { n: "03", t: "Run ML prediction", d: "The trained model returns probability, amount, range, confidence, and explainable factors." },
];

export default function Landing() {
  return (
    <PageTransition>
      <Hero />
      <FeatureGrid />
      <HowItWorks />
      <CTA />
    </PageTransition>
  );
}

function Hero() {
  return (
    <section className="container relative pb-20 pt-16 md:pt-24">
      <motion.div variants={stagger(0.1)} initial="hidden" animate="visible" className="mx-auto max-w-3xl text-center">
        <motion.div variants={fadeUp}>
          <Badge variant="outline" className="gap-1.5 border-primary/30 bg-primary/5 px-3 py-1">
            <Plane className="h-3 w-3 text-primary" />
            <span className="text-[11px] font-medium tracking-wide">Indian Aviation Intelligence Platform</span>
          </Badge>
        </motion.div>
        <motion.h1 variants={fadeUp} className="mt-6 text-4xl font-bold tracking-tight md:text-6xl">
          Flight booking and compensation prediction, powered by explainable ML.
        </motion.h1>
        <motion.p variants={fadeUp} className="mx-auto mt-5 max-w-xl text-balance text-base text-muted-foreground md:text-lg">
          Search flights, generate tickets, simulate disruptions, and estimate DGCA-related compensation outcomes using trained model inference.
        </motion.p>
        <motion.div variants={fadeUp} className="mt-9 flex flex-wrap items-center justify-center gap-3">
          <Button size="lg" asChild>
            <Link to="/flights">Search flights <ArrowRight className="h-4 w-4" /></Link>
          </Button>
          <Button variant="subtle" size="lg" asChild>
            <Link to="/dashboard">Run prediction</Link>
          </Button>
        </motion.div>
      </motion.div>
      <HeroPreview />
    </section>
  );
}

function HeroPreview() {
  return (
    <motion.div initial={{ opacity: 0, y: 40, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} transition={{ delay: 0.4, duration: 0.7 }} className="mx-auto mt-16 max-w-4xl">
      <GlassCard hover={false} className="p-6 md:p-8">
        <div className="grid gap-4 md:grid-cols-3">
          <StatCell label="Eligibility" value="88.5%" accent="emerald" />
          <StatCell label="Estimate" value="INR 8,483" accent="primary" large />
          <StatCell label="Model" value="Gradient Boosting" accent="secondary" />
        </div>
        <div className="mt-5 rounded-xl border border-white/10 bg-white/[0.02] p-4 text-sm text-muted-foreground">
          Top factors: delay duration, delay reason, arrival delay, route distance, and departure delay. Traceable, logged, and model-backed.
        </div>
      </GlassCard>
    </motion.div>
  );
}

function StatCell({ label, value, accent = "primary", large }) {
  const accentMap = {
    primary: "from-primary/20 to-primary/5 text-primary",
    secondary: "from-secondary/20 to-secondary/5 text-secondary-foreground",
    emerald: "from-emerald-500/20 to-emerald-500/5 text-emerald-300",
  };
  return (
    <div className={`rounded-xl border border-white/10 bg-gradient-to-br p-4 ${accentMap[accent]}`}>
      <div className="text-[11px] uppercase tracking-wider opacity-80">{label}</div>
      <div className={`mt-1.5 font-semibold text-foreground ${large ? "text-3xl" : "text-lg"}`}>{value}</div>
    </div>
  );
}

function FeatureGrid() {
  return (
    <section className="container py-20">
      <div className="mx-auto max-w-2xl text-center">
        <Badge variant="outline">Platform</Badge>
        <h2 className="mt-3 text-3xl font-bold tracking-tight md:text-4xl">
          Built as a full aviation workflow.
        </h2>
      </div>
      <motion.div variants={stagger(0.06)} initial="hidden" whileInView="visible" viewport={{ once: true, margin: "-80px" }} className="mt-12 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
        {FEATURES.map((f) => (
          <motion.div key={f.title} variants={fadeUp}>
            <GlassCard className="h-full p-6">
              <div className="inline-flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-primary/30 to-secondary/20">
                <f.icon className="h-5 w-5 text-primary" />
              </div>
              <h3 className="mt-4 text-lg font-semibold">{f.title}</h3>
              <p className="mt-1 text-sm text-muted-foreground">{f.text}</p>
            </GlassCard>
          </motion.div>
        ))}
      </motion.div>
    </section>
  );
}

function HowItWorks() {
  return (
    <section className="container py-20">
      <div className="mx-auto max-w-2xl text-center">
        <Badge variant="outline">Workflow</Badge>
        <h2 className="mt-3 text-3xl font-bold tracking-tight md:text-4xl">One connected passenger journey.</h2>
      </div>
      <div className="mt-12 grid gap-6 md:grid-cols-3">
        {STEPS.map((s, i) => (
          <motion.div key={s.n} initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * 0.1, duration: 0.5 }}>
            <GlassCard className="h-full p-6">
              <div className="text-xs font-mono text-primary">{s.n}</div>
              <h3 className="mt-2 text-lg font-semibold">{s.t}</h3>
              <p className="mt-2 text-sm text-muted-foreground">{s.d}</p>
            </GlassCard>
          </motion.div>
        ))}
      </div>
    </section>
  );
}

function CTA() {
  return (
    <section className="container pb-20">
      <GlassCard hover={false} className="relative overflow-hidden p-10 text-center md:p-16">
        <div aria-hidden className="absolute inset-0 bg-grid-fade" />
        <div className="relative mx-auto max-w-xl">
          <h2 className="text-3xl font-bold tracking-tight md:text-4xl">Ready to test the platform?</h2>
          <p className="mt-3 text-muted-foreground">Start with flight search, then run a compensation prediction.</p>
          <div className="mt-6 flex justify-center gap-3">
            <Button size="lg" asChild>
              <Link to="/flights">Book a flight <ArrowRight className="h-4 w-4" /></Link>
            </Button>
            <Button variant="subtle" size="lg" asChild>
              <Link to="/about">Architecture</Link>
            </Button>
          </div>
        </div>
      </GlassCard>
    </section>
  );
}
