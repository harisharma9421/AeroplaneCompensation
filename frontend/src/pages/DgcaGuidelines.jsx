import { useMemo, useState } from "react";
import {
  BadgeIndianRupee,
  BriefcaseBusiness,
  Clock,
  CircleX,
  FileText,
  HelpCircle,
  Search,
  ShieldCheck,
  TicketX,
} from "lucide-react";
import PageTransition from "@/components/layout/PageTransition";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

const REFERENCES = [
  {
    label: "DGCA Passenger Charter",
    url: "https://www.dgca.gov.in/digigov-portal/?page=jsp/dgca/InventoryList/PassengerGrievance/PassengerCharter.pdf",
  },
  {
    label: "DGCA CAR Section 3, Series M, Part IV",
    url: "https://www.dgca.gov.in/digigov-portal/Upload?attachId=we1PSlOuQhYdHcwKKrm7ew%3D%3D&flag=iframeAttachView",
  },
  {
    label: "DGCA Baggage Rules",
    url: "https://www.dgca.gov.in/digigov-portal/?page=jsp/dgca/InventoryList/Passenger/Baggage+Rules.pdf",
  },
];

const RIGHTS = [
  {
    icon: Clock,
    title: "Flight Delay Rights",
    text: "Passengers may be entitled to meals, refreshments, communication support, hotel accommodation, transfers, refund, or alternative travel depending on delay length, block time, and operational circumstances.",
    tags: ["meals", "hotel", "refund"],
  },
  {
    icon: CircleX,
    title: "Cancellation Rights",
    text: "Airlines must offer a refund or alternate flight when a cancellation affects a confirmed passenger. Additional compensation depends on notice period, airline responsibility, and whether an acceptable alternative is provided.",
    tags: ["alternate flight", "notice", "refund"],
  },
  {
    icon: TicketX,
    title: "Denied Boarding",
    text: "When a passenger with a confirmed booking is denied boarding against their will, compensation and care obligations may apply unless the passenger voluntarily accepts airline benefits.",
    tags: ["overbooking", "voluntary", "compensation"],
  },
  {
    icon: BadgeIndianRupee,
    title: "Refund Policies",
    text: "Refunds should be processed to the original mode or agreed channel within the applicable timeline. Taxes and statutory charges are refundable where required by the Passenger Charter.",
    tags: ["timeline", "taxes", "unused ticket"],
  },
  {
    icon: BriefcaseBusiness,
    title: "Baggage Compensation",
    text: "Loss, delay, or damage to baggage is handled under airline baggage rules and applicable carriage limits. Passengers should report issues before leaving the airport and keep receipts and baggage tags.",
    tags: ["lost", "damaged", "delayed"],
  },
  {
    icon: ShieldCheck,
    title: "Eligibility Conditions",
    text: "Eligibility depends on confirmed booking, timely airport reporting, disruption cause, delay or cancellation facts, airline notices, alternative flight availability, and refund status.",
    tags: ["confirmed booking", "cause", "evidence"],
  },
];

const TABLES = [
  { event: "Delay", trigger: "Long delay based on flight block time", airline: "Care facilities, refund or alternative travel where applicable" },
  { event: "Cancellation", trigger: "Cancellation without adequate notice or acceptable alternative", airline: "Refund or alternate flight, plus possible compensation when airline-responsible" },
  { event: "Denied boarding", trigger: "Confirmed passenger denied boarding involuntarily", airline: "Compensation, refund or alternate travel, and care support" },
  { event: "Refund", trigger: "Unused ticket, cancellation, or qualifying disruption", airline: "Refund within applicable Passenger Charter timelines" },
  { event: "Baggage", trigger: "Loss, delay, or damage reported to airline", airline: "Process claim under baggage liability rules and airline policy" },
];

const FAQS = [
  ["Does every delay create cash compensation?", "No. DGCA-style eligibility depends on delay duration, route/block time, cause, airline responsibility, and whether refund or alternative travel was offered."],
  ["What should I keep as evidence?", "Boarding pass, ticket, booking email, delay/cancellation message, baggage tag, expense receipts, refund request ID, and airline replies."],
  ["Can weather make a claim ineligible?", "Often yes for cash compensation, but care facilities or refund and alternative travel may still apply depending on the disruption."],
  ["How does the AI use these rules?", "The ML model estimates eligibility and amount from disruption features, airline behavior, congestion, weather, refund status, route type, and passenger class. It does not replace DGCA or airline decisions."],
];

function matches(item, term) {
  const text = JSON.stringify(item).toLowerCase();
  return text.includes(term.toLowerCase());
}

export default function DgcaGuidelines() {
  const [query, setQuery] = useState("");
  const filteredRights = useMemo(
    () => RIGHTS.filter((item) => !query || matches(item, query)),
    [query],
  );
  const filteredFaqs = useMemo(
    () => FAQS.filter((item) => !query || matches(item, query)),
    [query],
  );

  return (
    <PageTransition className="container py-10">
      <div className="mb-8 flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <div className="flex items-center gap-2 text-xs uppercase tracking-widest text-muted-foreground">
            <FileText className="h-3.5 w-3.5" /> DGCA passenger rights
          </div>
          <h1 className="mt-2 text-3xl font-bold tracking-tight md:text-4xl">
            DGCA Passenger Rights & Compensation Guidelines
          </h1>
          <p className="mt-2 max-w-3xl text-sm text-muted-foreground">
            A structured dashboard for delay, cancellation, denied boarding, refund, and baggage rights under Indian passenger protection guidance.
          </p>
        </div>
        <div className="relative w-full max-w-md">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input className="pl-10" placeholder="Search rights, refunds, baggage..." value={query} onChange={(e) => setQuery(e.target.value)} />
        </div>
      </div>

      <div className="mb-8 grid gap-3 md:grid-cols-3">
        {REFERENCES.map((ref) => (
          <a key={ref.label} href={ref.url} target="_blank" rel="noreferrer" className="rounded-lg border border-white/10 bg-white/[0.04] p-4 text-sm transition hover:border-primary/40">
            <div className="font-medium">{ref.label}</div>
            <div className="mt-1 text-xs text-muted-foreground">Official DGCA reference</div>
          </a>
        ))}
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {filteredRights.map(({ icon: Icon, title, text, tags }) => (
          <Card key={title}>
            <CardHeader className="space-y-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/15">
                <Icon className="h-5 w-5 text-primary" />
              </div>
              <CardTitle className="text-lg">{title}</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm leading-6 text-muted-foreground">{text}</p>
              <div className="mt-4 flex flex-wrap gap-2">
                {tags.map((tag) => <Badge key={tag} variant="secondary">{tag}</Badge>)}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="mt-8">
        <CardHeader>
          <CardTitle>Compensation & Responsibility Table</CardTitle>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="text-xs uppercase text-muted-foreground">
              <tr>
                <th className="border-b border-white/10 py-3">Event</th>
                <th className="border-b border-white/10 py-3">Eligibility Signal</th>
                <th className="border-b border-white/10 py-3">Airline Responsibility</th>
              </tr>
            </thead>
            <tbody>
              {TABLES.filter((row) => !query || matches(row, query)).map((row) => (
                <tr key={row.event}>
                  <td className="border-b border-white/5 py-4 font-medium">{row.event}</td>
                  <td className="border-b border-white/5 py-4 text-muted-foreground">{row.trigger}</td>
                  <td className="border-b border-white/5 py-4 text-muted-foreground">{row.airline}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>

      <Card className="mt-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><HelpCircle className="h-5 w-5" /> FAQ</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-3">
          {filteredFaqs.map(([question, answer]) => (
            <details key={question} className="rounded-lg border border-white/10 bg-white/[0.03] p-4">
              <summary className="cursor-pointer font-medium">{question}</summary>
              <p className="mt-3 text-sm leading-6 text-muted-foreground">{answer}</p>
            </details>
          ))}
        </CardContent>
      </Card>
    </PageTransition>
  );
}
