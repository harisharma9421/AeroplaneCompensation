import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Lock, Mail, Sparkles, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import PageTransition from "@/components/layout/PageTransition";
import { useAuth } from "@/context/AuthContext";
import { useToast } from "@/hooks/useToast";

export default function Signup() {
  const { signup } = useAuth();
  const nav = useNavigate();
  const { toast } = useToast();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [loading, setLoading] = useState(false);

  async function onSubmit(e) {
    e.preventDefault();
    if (form.password.length < 8) {
      toast({ variant: "destructive", title: "Password too short", description: "Minimum 8 characters." });
      return;
    }
    setLoading(true);
    try {
      await signup(form);
      toast({ variant: "success", title: "Account created", description: `Welcome, ${form.name}!` });
      nav("/dashboard", { replace: true });
    } catch (err) {
      toast({ variant: "destructive", title: "Signup failed", description: err.message });
    } finally {
      setLoading(false);
    }
  }

  return (
    <PageTransition className="container grid min-h-[calc(100vh-4rem)] place-items-center py-10">
      <motion.div
        initial={{ opacity: 0, y: 20, scale: 0.98 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.45 }}
        className="w-full max-w-md"
      >
        <Card className="glass-strong">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl">Create your account</CardTitle>
            <CardDescription>Start predicting in under a minute.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={onSubmit} className="space-y-4">
              <Field icon={User}  label="Full name"  autoComplete="name"
                value={form.name}  onChange={(v) => setForm((s) => ({ ...s, name: v }))} />
              <Field icon={Mail}  label="Email" type="email" autoComplete="email"
                value={form.email} onChange={(v) => setForm((s) => ({ ...s, email: v }))} />
              <Field icon={Lock}  label="Password" type="password" autoComplete="new-password"
                value={form.password} onChange={(v) => setForm((s) => ({ ...s, password: v }))} />

              <Button type="submit" className="w-full" size="lg" disabled={loading}>
                <Sparkles className="h-4 w-4" />
                {loading ? "Creating…" : "Create account"}
              </Button>
            </form>

            <p className="mt-6 text-center text-sm text-muted-foreground">
              Already registered?{" "}
              <Link to="/login" className="font-medium text-primary hover:underline">
                Sign in
              </Link>
            </p>
          </CardContent>
        </Card>
      </motion.div>
    </PageTransition>
  );
}

function Field({ icon: Icon, label, value, onChange, ...rest }) {
  return (
    <div className="space-y-2">
      <Label>{label}</Label>
      <div className="relative">
        <Icon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input className="pl-10" value={value} onChange={(e) => onChange(e.target.value)} required {...rest} />
      </div>
    </div>
  );
}
