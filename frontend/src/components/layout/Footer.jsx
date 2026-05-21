import { Link } from "react-router-dom";
import { Plane } from "lucide-react";

export default function Footer() {
  return (
    <footer className="mt-24 border-t border-white/5 bg-background/30 backdrop-blur-sm">
      <div className="container grid gap-8 py-12 md:grid-cols-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-md bg-gradient-to-br from-primary to-secondary">
              <Plane className="h-3.5 w-3.5 text-primary-foreground" />
            </span>
            <span className="font-semibold">SkyClaim</span>
          </div>
          <p className="mt-3 max-w-xs text-sm text-muted-foreground">
            Hybrid AI + DGCA compliance for Indian flight compensation.
            Advisory use only.
          </p>
        </div>

        <FooterCol title="Product" links={[
          ["Predict", "/dashboard"], ["Flights", "/flights"],
          ["Blog", "/blog"], ["Assistant", "/chat"],
        ]} />
        <FooterCol title="Company" links={[
          ["About", "/about"], ["History", "/history"],
        ]} />
        <FooterCol title="Legal" links={[
          ["DGCA CAR 3-M-IV", "https://www.dgca.gov.in/"],
          ["Privacy", "/about#privacy"],
        ]} />
      </div>
      <div className="border-t border-white/5 py-6 text-center text-xs text-muted-foreground">
        © {new Date().getFullYear()} SkyClaim · Built with React, Spring Boot, TensorFlow and LangChain.
      </div>
    </footer>
  );
}

function FooterCol({ title, links }) {
  return (
    <div>
      <div className="text-xs font-semibold uppercase tracking-wider text-foreground">{title}</div>
      <ul className="mt-3 space-y-2">
        {links.map(([label, href]) => (
          <li key={href}>
            {href.startsWith("http") ? (
              <a className="text-sm text-muted-foreground hover:text-foreground" href={href} target="_blank" rel="noreferrer">{label}</a>
            ) : (
              <Link className="text-sm text-muted-foreground hover:text-foreground" to={href}>{label}</Link>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
