import { useState } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, ExternalLink, Key, Newspaper } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import PageTransition from "@/components/layout/PageTransition";
import GlassCard from "@/components/common/GlassCard";
import { fetchAviationNews } from "@/services/newsService";
import { formatDate } from "@/lib/utils";
import { fadeUp, stagger } from "@/animations/variants";

const CATS = [
  { id: "all",      label: "All" },
  { id: "delay",    label: "Delays & cancellations" },
  { id: "airlines", label: "Airlines" },
  { id: "aviation", label: "Aviation" },
];

export default function Blog() {
  const [category, setCategory] = useState("all");

  const { data, isLoading, isError, error, refetch, isFetching } = useQuery({
    queryKey: ["news", category],
    queryFn:  ({ signal }) => fetchAviationNews({ category, signal, pageSize: 24 }),
    staleTime: 5 * 60 * 1000,
    retry: 1,
  });

  return (
    <PageTransition className="container py-10">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs uppercase tracking-widest text-muted-foreground">
            <Newspaper className="h-3.5 w-3.5" /> Aviation Newsroom
          </div>
          <h1 className="mt-1 text-3xl font-bold tracking-tight md:text-4xl">
            Live aviation <span className="gradient-text">headlines</span>
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">Fetched from NewsAPI, cached for 5 minutes.</p>
        </div>

        <div className="flex flex-wrap gap-2">
          {CATS.map((c) => (
            <Button
              key={c.id} size="sm"
              variant={category === c.id ? "default" : "subtle"}
              onClick={() => setCategory(c.id)}
            >
              {c.label}
            </Button>
          ))}
        </div>
      </div>

      {isError && error?.code === "NO_KEY" && <NoKey />}
      {isError && error?.code !== "NO_KEY" && (
        <GlassCard hover={false} className="p-6 text-sm">
          <div className="flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-amber-400" />
            <div>
              <div className="font-medium">Couldn't fetch news</div>
              <div className="text-muted-foreground">{error.message}</div>
              <Button size="sm" variant="outline" className="mt-3" onClick={() => refetch()}>Retry</Button>
            </div>
          </div>
        </GlassCard>
      )}

      {(isLoading || isFetching && !data) && <NewsGridSkeleton />}

      {data?.length ? (
        <motion.div
          key={category}
          variants={stagger(0.04)} initial="hidden" animate="visible"
          className="grid gap-5 md:grid-cols-2 lg:grid-cols-3"
        >
          {data.map((a) => (
            <motion.a
              key={a.id}
              href={a.url}
              target="_blank"
              rel="noreferrer"
              variants={fadeUp}
              className="group"
            >
              <Card className="h-full overflow-hidden transition-all group-hover:-translate-y-1 group-hover:border-primary/40 group-hover:shadow-glow">
                <div className="relative h-44 w-full overflow-hidden">
                  {a.image ? (
                    <img
                      src={a.image} alt="" loading="lazy"
                      className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
                      onError={(e) => { e.currentTarget.style.display = "none"; }}
                    />
                  ) : (
                    <div className="grid h-full place-items-center bg-gradient-to-br from-primary/20 to-secondary/20 text-muted-foreground">
                      <Newspaper className="h-10 w-10" />
                    </div>
                  )}
                  <div className="absolute inset-x-0 bottom-0 flex items-end bg-gradient-to-t from-black/80 to-transparent p-3">
                    <Badge variant="outline" className="backdrop-blur-sm">{a.source}</Badge>
                  </div>
                </div>
                <CardContent className="p-5">
                  <div className="text-[11px] text-muted-foreground">{formatDate(a.publishedAt)}</div>
                  <h3 className="mt-1 line-clamp-2 text-base font-semibold leading-snug">
                    {a.title}
                  </h3>
                  <p className="mt-2 line-clamp-3 text-sm text-muted-foreground">
                    {a.description || "Read the full story on the publisher's site."}
                  </p>
                  <div className="mt-4 inline-flex items-center gap-1 text-xs font-medium text-primary">
                    Read article <ExternalLink className="h-3 w-3" />
                  </div>
                </CardContent>
              </Card>
            </motion.a>
          ))}
        </motion.div>
      ) : (!isLoading && !isError && (
        <GlassCard hover={false} className="p-10 text-center text-sm text-muted-foreground">
          No articles match this filter right now.
        </GlassCard>
      ))}
    </PageTransition>
  );
}

function NoKey() {
  return (
    <GlassCard hover={false} className="p-8">
      <div className="flex items-start gap-4">
        <div className="grid h-10 w-10 flex-shrink-0 place-items-center rounded-lg bg-amber-500/20 text-amber-300">
          <Key className="h-5 w-5" />
        </div>
        <div className="text-sm">
          <div className="text-base font-semibold">NewsAPI key not configured</div>
          <p className="mt-1 text-muted-foreground">
            Add <code className="rounded bg-white/10 px-1.5 py-0.5 text-foreground">VITE_NEWS_API_KEY</code>
            {" "}to your <code className="rounded bg-white/10 px-1.5 py-0.5 text-foreground">.env</code> and restart the dev server.
            Grab a free key at <a className="text-primary hover:underline" href="https://newsapi.org" target="_blank" rel="noreferrer">newsapi.org</a>.
          </p>
          <p className="mt-2 text-xs text-muted-foreground">
            For production, proxy via the Spring Boot backend and point{" "}
            <code className="rounded bg-white/10 px-1.5 py-0.5 text-foreground">VITE_NEWS_API_BASE</code>
            {" "}at that endpoint to keep the key server-side.
          </p>
        </div>
      </div>
    </GlassCard>
  );
}

function NewsGridSkeleton() {
  return (
    <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: 6 }).map((_, i) => (
        <Card key={i} className="overflow-hidden">
          <Skeleton className="h-44 w-full" />
          <CardContent className="space-y-2 p-5">
            <Skeleton className="h-3 w-24" />
            <Skeleton className="h-5 w-full" />
            <Skeleton className="h-3 w-5/6" />
            <Skeleton className="h-3 w-2/3" />
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
