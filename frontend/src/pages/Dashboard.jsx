import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { useMutation } from "@tanstack/react-query";
import { ArrowLeft, ArrowRight, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import PageTransition from "@/components/layout/PageTransition";
import Stepper from "@/components/dashboard/Stepper";
import StepOne from "@/components/dashboard/StepOne";
import StepTwo from "@/components/dashboard/StepTwo";
import StepThree from "@/components/dashboard/StepThree";
import { predict } from "@/services/predictionService";
import { useToast } from "@/hooks/useToast";
import { slideHoriz } from "@/animations/variants";

const STEPS = ["Flight", "Delay", "Ticket"];

const DEFAULT = {
  airline:                   "IndiGo",
  source_airport:            "DEL",
  destination_airport:       "BLR",
  distance_km:               1740,
  delay_minutes:             240,
  cancellation:              0,
  cancellation_notice_hours: -1,
  delay_reason:              "technical",
  ticket_price:              6500,
  flight_time:               "morning",
  day_of_week:               1,
  passenger_type:            "economy",
  overbooking:               0,
  denied_boarding:           0,
  domestic_international:    "domestic",
  departure_delay_minutes:   240,
  arrival_delay_minutes:     240,
  weather_condition:         "clear",
  refund_status:             "not_requested",
  alternative_flight_offered: 0,
};

export default function Dashboard() {
  const nav = useNavigate();
  const { toast } = useToast();
  const [step, setStep] = useState(0);
  const [dir, setDir]   = useState(1);
  const [form, setForm] = useState(DEFAULT);

  const update = (k, v) => setForm((s) => ({ ...s, [k]: v }));

  const mutation = useMutation({
    mutationFn: predict,
    onSuccess: (data) => {
      sessionStorage.setItem("skyclaim:lastResult", JSON.stringify({ result: data, input: form }));
      nav("/result");
    },
    onError: (err) => toast({
      variant: "destructive",
      title: "Prediction failed",
      description: err.message,
    }),
  });

  const go = (delta) => {
    setDir(delta);
    setStep((s) => Math.max(0, Math.min(STEPS.length - 1, s + delta)));
  };

  const onSubmit = (e) => {
    e.preventDefault();
    if (step < STEPS.length - 1) { go(1); return; }
    mutation.mutate(form);
  };

  return (
    <PageTransition className="container max-w-3xl py-10">
      <div className="mb-10 text-center">
        <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
          Run a <span className="gradient-text">prediction</span>
        </h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Three steps. Trained ML inference with probability, confidence, and feature explanations.
        </p>
      </div>

      <Stepper steps={STEPS} current={step} />

      <Card className="mt-10">
        <CardHeader>
          <CardTitle>
            Step {step + 1} — {["Flight details", "Delay details", "Ticket details"][step]}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={onSubmit} className="space-y-8">
            <div className="relative min-h-[320px]">
              <AnimatePresence mode="wait" custom={dir}>
                <motion.div
                  key={step}
                  custom={dir}
                  variants={slideHoriz(dir)}
                  initial="hidden"
                  animate="visible"
                  exit="exit"
                >
                  {step === 0 && <StepOne   form={form} update={update} />}
                  {step === 1 && <StepTwo   form={form} update={update} />}
                  {step === 2 && <StepThree form={form} update={update} />}
                </motion.div>
              </AnimatePresence>
            </div>

            <div className="flex items-center justify-between pt-2">
              <Button type="button" variant="outline" disabled={step === 0} onClick={() => go(-1)}>
                <ArrowLeft className="h-4 w-4" /> Back
              </Button>

              {step < STEPS.length - 1 ? (
                <Button type="submit">
                  Next <ArrowRight className="h-4 w-4" />
                </Button>
              ) : (
                <Button type="submit" disabled={mutation.isPending} size="lg">
                  <Sparkles className="h-4 w-4" />
                  {mutation.isPending ? "Predicting…" : "Predict"}
                </Button>
              )}
            </div>
          </form>
        </CardContent>
      </Card>
    </PageTransition>
  );
}
