import { Suspense, lazy } from "react";
import { Route, Routes, useLocation } from "react-router-dom";
import { AnimatePresence } from "framer-motion";

import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import GradientBg from "@/components/common/GradientBg";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import ProtectedRoute from "@/components/common/ProtectedRoute";

// Public pages — bundled eagerly so the landing load is snappy.
import Landing from "@/pages/Landing";
import About   from "@/pages/About";
import Login   from "@/pages/Login";
import Signup  from "@/pages/Signup";

// Prediction flow — eager load (avoids Vite dynamic-import failures on /result).
import Dashboard from "@/pages/Dashboard";
import Result from "@/pages/Result";
import RouteErrorBoundary from "@/components/common/RouteErrorBoundary";

const History   = lazy(() => import("@/pages/History"));
const Chat      = lazy(() => import("@/pages/Chat"));
const Blog      = lazy(() => import("@/pages/Blog"));
const Flights   = lazy(() => import("@/pages/Flights"));
const DgcaGuidelines = lazy(() => import("@/pages/DgcaGuidelines"));

function NotFound() {
  return (
    <div className="container grid min-h-[60vh] place-items-center text-center">
      <div>
        <div className="text-6xl font-bold gradient-text">404</div>
        <p className="mt-2 text-sm text-muted-foreground">That runway doesn't exist.</p>
      </div>
    </div>
  );
}

export default function App() {
  const location = useLocation();
  return (
    <div className="relative flex min-h-screen flex-col">
      <GradientBg />
      <Navbar />
      <div className="flex-1">
        <Suspense
          fallback={
            <div className="flex h-[60vh] items-center justify-center">
              <LoadingSpinner label="Loading…" />
            </div>
          }
        >
          <AnimatePresence mode="wait">
            <Routes location={location} key={location.pathname}>
              {/* Public */}
              <Route path="/"        element={<Landing />} />
              <Route path="/about"   element={<About />} />
              <Route path="/login"   element={<Login />} />
              <Route path="/signup"  element={<Signup />} />
              <Route path="/blog"    element={<Blog />} />
              <Route path="/flights" element={<Flights />} />
              <Route path="/dgca-guidelines" element={<DgcaGuidelines />} />

              {/* Protected */}
              <Route
                path="/dashboard"
                element={(
                  <ProtectedRoute>
                    <RouteErrorBoundary><Dashboard /></RouteErrorBoundary>
                  </ProtectedRoute>
                )}
              />
              <Route
                path="/result"
                element={(
                  <ProtectedRoute>
                    <RouteErrorBoundary><Result /></RouteErrorBoundary>
                  </ProtectedRoute>
                )}
              />
              <Route path="/history"   element={<ProtectedRoute><History /></ProtectedRoute>} />
              <Route path="/chat"      element={<ProtectedRoute><Chat /></ProtectedRoute>} />

              <Route path="*" element={<NotFound />} />
            </Routes>
          </AnimatePresence>
        </Suspense>
      </div>
      <Footer />
    </div>
  );
}
