import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Bot, MessageSquareText, Send, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import PageTransition from "@/components/layout/PageTransition";
import { askAssistant } from "@/services/chatService";
import { useToast } from "@/hooks/useToast";
import { cn } from "@/lib/cn";

const STARTERS = [
  "What are my DGCA rights for a 5-hour delay?",
  "Why did my weather-delayed flight not qualify?",
  "How is the compensation amount calculated?",
  "Is the ₹10,000 cap per ticket or per passenger?",
];

export default function Chat() {
  const { toast } = useToast();
  const endRef = useRef(null);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hi — I'm the SkyClaim assistant. Ask me anything about Indian flight "
        + "compensation, or paste your flight details and I'll walk you through "
        + "the DGCA decision.",
    },
  ]);
  const [input, setInput]       = useState("");
  const [loading, setLoading]   = useState(false);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, loading]);

  async function send(text) {
    const content = (text ?? input).trim();
    if (!content) return;
    setInput("");

    const userMsg      = { role: "user", content };
    const placeholder  = { role: "assistant", content: "", pending: true };
    const nextMessages = [...messages, userMsg, placeholder];
    setMessages(nextMessages);
    setLoading(true);

    try {
      const lastBundle = JSON.parse(sessionStorage.getItem("skyclaim:lastResult") || "null");
      const res = await askAssistant({
        question: content,
        ...(lastBundle?.input || {}),
      });
      const reply = res?.explanation || "I don't have enough context to answer that yet. Try running a prediction first.";
      setMessages((m) => {
        const copy = [...m];
        copy[copy.length - 1] = { role: "assistant", content: reply };
        return copy;
      });
    } catch (err) {
      const detail = err.data?.detail || err.message;
      const desc = Array.isArray(detail)
        ? detail.map((d) => d.msg || JSON.stringify(d)).join(" ")
        : detail;
      toast({ variant: "destructive", title: "Assistant error", description: desc });
      setMessages((m) => m.slice(0, -1));
    } finally {
      setLoading(false);
    }
  }

  return (
    <PageTransition className="container max-w-3xl py-10">
      <div className="mb-6 flex items-center gap-2 text-xs uppercase tracking-widest text-muted-foreground">
        <MessageSquareText className="h-3.5 w-3.5" /> AI assistant (LangChain · DGCA)
      </div>

      <Card className="flex min-h-[70vh] flex-col">
        <CardHeader className="flex-row items-center justify-between border-b border-white/5">
          <CardTitle className="flex items-center gap-2">
            <span className="grid h-8 w-8 place-items-center rounded-lg bg-gradient-to-br from-primary to-secondary">
              <Bot className="h-4 w-4 text-primary-foreground" />
            </span>
            SkyClaim Assistant
          </CardTitle>
          <span className="text-xs text-muted-foreground">Grounded in CAR 3-M-IV</span>
        </CardHeader>

        <CardContent className="flex flex-1 flex-col gap-4 overflow-y-auto p-6">
          <AnimatePresence initial={false}>
            {messages.map((m, i) => <Bubble key={i} msg={m} />)}
          </AnimatePresence>
          <div ref={endRef} />
        </CardContent>

        <div className="border-t border-white/5 p-4">
          {messages.length < 3 && (
            <div className="mb-3 flex flex-wrap gap-2">
              {STARTERS.map((s) => (
                <Button key={s} size="sm" variant="subtle" onClick={() => send(s)}>
                  {s}
                </Button>
              ))}
            </div>
          )}
          <form
            onSubmit={(e) => { e.preventDefault(); send(); }}
            className="flex items-end gap-2"
          >
            <Textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
              }}
              placeholder="Ask anything about your flight or DGCA rules…"
              rows={1}
              className="min-h-[48px] resize-none"
            />
            <Button type="submit" disabled={loading || !input.trim()}>
              <Send className="h-4 w-4" />
            </Button>
          </form>
        </div>
      </Card>
    </PageTransition>
  );
}

function Bubble({ msg }) {
  const isUser = msg.role === "user";
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.25 }}
      className={cn("flex gap-3", isUser ? "justify-end" : "justify-start")}
    >
      {!isUser && (
        <div className="mt-1 grid h-8 w-8 flex-shrink-0 place-items-center rounded-lg bg-gradient-to-br from-primary to-secondary">
          <Bot className="h-4 w-4 text-primary-foreground" />
        </div>
      )}
      <div className={cn(
        "max-w-[80%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm leading-relaxed",
        isUser
          ? "bg-gradient-to-br from-primary to-secondary text-primary-foreground"
          : "glass text-foreground"
      )}>
        {msg.pending ? <TypingDots /> : msg.content}
      </div>
      {isUser && (
        <div className="mt-1 grid h-8 w-8 flex-shrink-0 place-items-center rounded-lg bg-white/10">
          <User className="h-4 w-4 text-foreground/80" />
        </div>
      )}
    </motion.div>
  );
}

function TypingDots() {
  return (
    <span className="inline-flex items-end gap-1 py-1">
      {[0, 1, 2].map((i) => (
        <motion.span
          key={i}
          className="inline-block h-1.5 w-1.5 rounded-full bg-muted-foreground"
          animate={{ y: [0, -4, 0], opacity: [0.3, 1, 0.3] }}
          transition={{ duration: 0.9, repeat: Infinity, delay: i * 0.12 }}
        />
      ))}
    </span>
  );
}
