import * as React from "react";
import {
  Toast, ToastClose, ToastDescription, ToastProvider,
  ToastTitle, ToastViewport,
} from "@/components/ui/toast";

const ToastContext = React.createContext(null);

export function ToastRoot({ children }) {
  const [toasts, setToasts] = React.useState([]);

  const toast = React.useCallback((payload) => {
    const id = crypto.randomUUID();
    setToasts((s) => [...s, { id, duration: 4000, ...payload }]);
    return id;
  }, []);

  const dismiss = React.useCallback((id) => {
    setToasts((s) => s.filter((t) => t.id !== id));
  }, []);

  return (
    <ToastContext.Provider value={{ toast, dismiss }}>
      <ToastProvider swipeDirection="right">
        {children}
        {toasts.map(({ id, title, description, variant, duration }) => (
          <Toast key={id} variant={variant} duration={duration}
            onOpenChange={(o) => !o && dismiss(id)}>
            <div className="grid gap-0.5">
              {title && <ToastTitle>{title}</ToastTitle>}
              {description && <ToastDescription>{description}</ToastDescription>}
            </div>
            <ToastClose />
          </Toast>
        ))}
        <ToastViewport />
      </ToastProvider>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const ctx = React.useContext(ToastContext);
  if (!ctx) throw new Error("useToast must be inside <ToastRoot>");
  return ctx;
}
