export function formatINR(n) {
  if (n == null || Number.isNaN(Number(n))) return "-";
  return "INR " + Number(n).toLocaleString("en-IN", { maximumFractionDigits: 0 });
}

export function formatDate(d) {
  if (!d) return "-";
  const date = typeof d === "string" ? new Date(d) : d;
  return date.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatDuration(minutes) {
  if (minutes == null) return "-";
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return h ? `${h}h ${m}m` : `${m}m`;
}
