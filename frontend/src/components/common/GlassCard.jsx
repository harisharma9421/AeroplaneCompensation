import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import { cardHover } from "@/animations/variants";

export default function GlassCard({ children, className, hover = true, ...props }) {
  return (
    <motion.div
      initial="rest"
      whileHover={hover ? "hover" : "rest"}
      animate="rest"
      variants={cardHover}
      className={cn("glass noise overflow-hidden", hover && "glass-hover", className)}
      {...props}
    >
      {children}
    </motion.div>
  );
}
