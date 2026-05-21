import { useEffect, useId, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { MapPin } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { searchAirports } from "@/services/flightService";
import { useDebounce } from "@/hooks/useDebounce";
import { cn } from "@/lib/cn";

export default function AirportInput({ label, value, onChange, placeholder = "City or airport code" }) {
  const listId = useId();
  const [query, setQuery] = useState(value);
  const [open, setOpen] = useState(false);
  const rootRef = useRef(null);
  const debouncedQuery = useDebounce(query, 300);

  useEffect(() => {
    setQuery(value);
  }, [value]);

  const { data: options = [] } = useQuery({
    queryKey: ["airports", debouncedQuery],
    queryFn: () => searchAirports(debouncedQuery, { region: "in" }),
    enabled: debouncedQuery.trim().length >= 2,
    staleTime: 5 * 60 * 1000,
  });

  useEffect(() => {
    const onDocClick = (e) => {
      if (rootRef.current && !rootRef.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, []);

  const pick = (airport) => {
    onChange(airport.iata);
    setQuery(airport.iata);
    setOpen(false);
  };

  const resolveAirportOnBlur = () => {
    const queryText = query.trim();
    const code = queryText.toUpperCase();

    if (/^[A-Z]{3}$/.test(code)) {
      onChange(code);
      setQuery(code);
      return;
    }

    if (!options.length) {
      return;
    }

    const normalized = queryText.toLowerCase();
    const exactMatch = options.find(
      (airport) =>
        airport.iata.toLowerCase() === normalized ||
        airport.city.toLowerCase() === normalized ||
        airport.name.toLowerCase() === normalized,
    );
    if (exactMatch) {
      pick(exactMatch);
      return;
    }

    if (options.length === 1) {
      pick(options[0]);
      return;
    }

    const prefixMatch = options.find(
      (airport) =>
        airport.city.toLowerCase().startsWith(normalized) ||
        airport.name.toLowerCase().startsWith(normalized),
    );
    if (prefixMatch) {
      pick(prefixMatch);
    }
  };

  return (
    <div className="space-y-2" ref={rootRef}>
      <Label htmlFor={listId}>{label}</Label>
      <div className="relative">
        <MapPin className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          id={listId}
          className="pl-10 uppercase"
          value={query}
          placeholder={placeholder}
          maxLength={64}
          autoComplete="off"
          onFocus={() => setOpen(true)}
          onChange={(e) => {
            const next = e.target.value;
            setQuery(next);
            setOpen(true);
            const code = next.trim().toUpperCase();
            if (code.length === 3 && /^[A-Z]{3}$/.test(code)) onChange(code);
          }}
          onBlur={resolveAirportOnBlur}
        />
        {open && options.length > 0 && (
          <ul
            className={cn(
              "absolute z-50 mt-1 max-h-56 w-full overflow-auto rounded-lg border border-white/10",
              "bg-card/95 py-1 text-sm shadow-xl backdrop-blur-xl",
            )}
          >
            {options.map((a) => (
              <li key={a.iata}>
                <button
                  type="button"
                  className="flex w-full flex-col px-3 py-2 text-left hover:bg-white/10"
                  onMouseDown={(e) => {
                    e.preventDefault();
                    pick(a);
                  }}
                >
                  <span className="font-medium">
                    {a.iata} · {a.city}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {a.name}
                    {a.country ? ` · ${a.country}` : ""}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
