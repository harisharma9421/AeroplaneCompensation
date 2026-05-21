import { NavLink, Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { LogOut, Plane, UserCircle2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/context/AuthContext";
import { cn } from "@/lib/cn";

const PUBLIC = [
  { to: "/",         label: "Home" },
  { to: "/about",    label: "About" },
  { to: "/flights",  label: "Flights" },
  { to: "/dgca-guidelines", label: "DGCA" },
  { to: "/blog",     label: "Blog" },
];

const PRIVATE = [
  { to: "/dashboard", label: "Predict" },
  { to: "/history",   label: "History" },
  { to: "/chat",      label: "Assistant" },
];

export default function Navbar() {
  const { isAuthenticated, user, logout } = useAuth();
  const nav = useNavigate();

  const links = [...PUBLIC, ...(isAuthenticated ? PRIVATE : [])];

  return (
    <motion.header
      initial={{ y: -16, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.4 }}
      className="sticky top-0 z-40 border-b border-white/5 bg-background/60 backdrop-blur-xl"
    >
      <div className="container flex h-16 items-center justify-between">
        <Link to="/" className="group flex items-center gap-2">
          <span className="relative inline-flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-primary to-secondary">
            <Plane className="h-4 w-4 text-primary-foreground" />
          </span>
          <span className="text-base font-semibold tracking-tight">
            SkyClaim <span className="text-xs font-normal text-muted-foreground">· DGCA</span>
          </span>
        </Link>

        <nav className="hidden items-center gap-1 md:flex">
          {links.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.to === "/"}
              className={({ isActive }) =>
                cn(
                  "relative rounded-md px-3 py-2 text-sm font-medium text-muted-foreground transition hover:text-foreground",
                  isActive && "text-foreground"
                )
              }
            >
              {({ isActive }) => (
                <>
                  {l.label}
                  {isActive && (
                    <motion.span
                      layoutId="nav-underline"
                      className="absolute inset-x-2 -bottom-0.5 h-0.5 rounded-full bg-gradient-to-r from-primary to-secondary"
                    />
                  )}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          {isAuthenticated ? (
            <>
              <div className="hidden items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs sm:flex">
                <UserCircle2 className="h-4 w-4 text-primary" />
                <span className="max-w-[160px] truncate text-foreground/90">
                  {user?.name || user?.email}
                </span>
              </div>
              <Button variant="subtle" size="sm" onClick={() => { logout(); nav("/"); }}>
                <LogOut className="h-4 w-4" /> Logout
              </Button>
            </>
          ) : (
            <>
              <Button variant="ghost" size="sm" asChild>
                <Link to="/login">Log in</Link>
              </Button>
              <Button size="sm" asChild>
                <Link to="/signup">Get started</Link>
              </Button>
            </>
          )}
        </div>
      </div>
    </motion.header>
  );
}
