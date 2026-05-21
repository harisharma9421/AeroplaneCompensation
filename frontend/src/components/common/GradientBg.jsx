export default function GradientBg() {
  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
      <div className="absolute -top-24 left-1/2 h-[600px] w-[900px] -translate-x-1/2 rounded-full bg-primary/20 blur-3xl animate-aurora" />
      <div className="absolute top-[30%] -right-40 h-[500px] w-[500px] rounded-full bg-secondary/25 blur-3xl animate-aurora" style={{ animationDelay: "-6s" }} />
      <div className="absolute bottom-[-10%] left-[-10%] h-[500px] w-[500px] rounded-full bg-primary/15 blur-3xl animate-aurora" style={{ animationDelay: "-12s" }} />
      {/* soft grid */}
      <div className="absolute inset-0 bg-[linear-gradient(to_right,hsl(var(--border)/0.15)_1px,transparent_1px),linear-gradient(to_bottom,hsl(var(--border)/0.15)_1px,transparent_1px)] bg-[size:54px_54px] [mask-image:radial-gradient(ellipse_at_center,black_30%,transparent_70%)]" />
    </div>
  );
}
