import axios from "axios";

/**
 * Aviation / airline news — NewsAPI.org.
 *
 * Direct browser calls expose the key, so for production you should move
 * this module to a Spring Boot passthrough (/news). The frontend can point
 * VITE_NEWS_API_BASE at that passthrough instead of newsapi.org.
 *
 * Graceful empty state when no key is configured — the Blog page shows
 * guidance instead of crashing.
 */

const KEY  = import.meta.env.VITE_NEWS_API_KEY || "";
const BASE = import.meta.env.VITE_NEWS_API_BASE || "https://newsapi.org/v2";

const client = axios.create({ baseURL: BASE, timeout: 12_000 });

// Uses `qInTitle` (title-only match) rather than `q` (title OR body) —
// otherwise broad terms like "India" or "flight" match any business or
// travel story that mentions the word once. Title-scoped matching gives
// us strictly aviation content.
const QUERIES = {
  all:      'airline OR airport OR aviation OR aircraft OR DGCA OR "flight delay" OR "flight cancellation"',
  delay:    '"flight delay" OR "flight cancellation" OR "flight compensation" OR "flight disruption" OR "flight diverted"',
  // '-"Indigo Girls"' filters the (confusingly named) rock band.
  airlines: '(IndiGo OR Vistara OR "Air India" OR SpiceJet OR "Akasa Air" OR "Star Air" OR airline) -"Indigo Girls" -"Indigo Child"',
  aviation: "aviation OR DGCA OR ICAO OR FAA OR aircraft",
};

export async function fetchAviationNews({ category = "all", pageSize = 20, signal } = {}) {
  if (!KEY) {
    const err = new Error("News API key not configured (VITE_NEWS_API_KEY).");
    err.code = "NO_KEY";
    throw err;
  }
  const { data } = await client.get("/everything", {
    params: {
      qInTitle: QUERIES[category] || QUERIES.all,
      language: "en",
      sortBy:   "publishedAt",
      pageSize,
      apiKey:   KEY,
    },
    signal,
  });
  return (data?.articles || []).map((a, i) => ({
    id:          `${a.source?.id || "src"}-${i}-${a.publishedAt}`,
    title:       a.title,
    description: a.description,
    url:         a.url,
    image:       a.urlToImage,
    source:      a.source?.name || "Unknown",
    publishedAt: a.publishedAt,
  }));
}
