import { motion } from "framer-motion";
import { BarChart3, Brain, FileCheck2, Layers, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import GlassCard from "@/components/common/GlassCard";
import PageTransition from "@/components/layout/PageTransition";
import { fadeUp, stagger } from "@/animations/variants";

const FACTORS = [
  ["Delay and cancellation context", "Departure delay, arrival delay, cancellation notice, denied boarding, and overbooking."],
  ["Operational conditions", "Delay reason, weather severity, airport congestion, route risk, peak-hour pressure, and holiday travel."],
  ["Passenger handling", "Ticket price, refund status, alternative flight offers, route type, and passenger class."],
  ["Airline behavior", "Airline-specific settlement and delay history learned from the training dataset."],
];

export default function About() {
  return (
    <PageTransition className="container py-14">
      <motion.div variants={stagger(0.08)} initial="hidden" animate="visible" className="mx-auto max-w-3xl text-center">
        <motion.div variants={fadeUp}>
          <Badge variant="outline">About SkyClaim</Badge>
        </motion.div>
        <motion.h1 variants={fadeUp} className="mt-4 text-4xl font-bold tracking-tight md:text-5xl">
          Model-first aviation intelligence for Indian passenger claims.
        </motion.h1>
        <motion.p variants={fadeUp} className="mx-auto mt-5 max-w-2xl text-muted-foreground">
          SkyClaim combines flight search, booking simulation, analytics, and explainable machine learning.
          Compensation predictions come from trained model inference with probabilities, trace IDs, and feature-level explanations.
        </motion.p>
      </motion.div>

      <div className="mx-auto mt-16 grid max-w-5xl gap-6 lg:grid-cols-3">
        {[
          { icon: Layers, t: "Data contract", d: "Validated flight, ticket, refund, weather, route, and airline features are normalized before inference." },
          { icon: Brain, t: "ML inference", d: "A serialized sklearn ensemble pipeline predicts eligibility, amount, and compensation range." },
          { icon: ShieldCheck, t: "Safety checks", d: "Rules are limited to impossible-value validation, authentication, and API security." },
        ].map((x, i) => (
          <motion.div key={x.t} initial={{ opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * 0.08 }}>
            <GlassCard className="h-full p-6">
              <div className="inline-flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-primary/30 to-secondary/20">
                <x.icon className="h-5 w-5 text-primary" />
              </div>
              <h3 className="mt-4 text-lg font-semibold">{x.t}</h3>
              <p className="mt-2 text-sm text-muted-foreground">{x.d}</p>
            </GlassCard>
          </motion.div>
        ))}
      </div>

      <div className="mx-auto mt-20 max-w-4xl">
        <div className="mb-6 flex items-center gap-3">
          <FileCheck2 className="h-5 w-5 text-primary" />
          <h2 className="text-2xl font-bold tracking-tight">Signals Used By The Model</h2>
        </div>
        <GlassCard hover={false} className="overflow-hidden">
          <table className="w-full text-sm">
            <thead className="border-b border-white/10 bg-white/[0.03]">
              <tr>
                <th className="px-6 py-3 text-left font-medium text-muted-foreground">Feature Group</th>
                <th className="px-6 py-3 text-left font-medium text-muted-foreground">Examples</th>
              </tr>
            </thead>
            <tbody>
              {FACTORS.map(([name, detail]) => (
                <tr key={name} className="border-b border-white/5 last:border-0 hover:bg-white/[0.02]">
                  <td className="px-6 py-3">{name}</td>
                  <td className="px-6 py-3 text-foreground/90">{detail}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </GlassCard>
      </div>

      <div className="mx-auto mt-10 max-w-4xl">
        <GlassCard hover={false} className="p-6">
          <div className="flex items-start gap-3">
            <BarChart3 className="mt-1 h-5 w-5 text-secondary" />
            <p className="text-sm text-muted-foreground">
              Each prediction includes probability distribution, confidence, model name, top factors, and a prediction trace ID.
              The output is advisory and should be reviewed against current airline and DGCA process before any formal claim.
            </p>
          </div>
        </GlassCard>
      </div>
    </PageTransition>
  );
}
