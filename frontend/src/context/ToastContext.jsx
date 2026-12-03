import React, { createContext, useContext, useState } from "react";
import { CheckCircle2, AlertTriangle, Info, X } from "lucide-react";

const ToastContext = createContext(null);

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);

  const showToast = (message, type = "success") => {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 4000);
  };

  return (
    <ToastContext.Provider value={{ showToast }}>
      {children}
      <div className="fixed bottom-5 right-5 z-50 flex flex-col gap-2.5 max-w-sm">
        {toasts.map((t) => (
          <div
            key={t.id}
            className={`flex items-center gap-3 px-4 py-3 rounded-xl shadow-lg border text-sm font-medium ${
              t.type === "error"
                ? "bg-red-50 border-red-200 text-red-900"
                : t.type === "info"
                ? "bg-cream border-cream-border text-forest-900"
                : "bg-forest-50 border-forest-200 text-forest-900"
            }`}
          >
            {t.type === "error" ? (
              <AlertTriangle className="w-4 h-4 text-red-600 shrink-0" />
            ) : t.type === "info" ? (
              <Info className="w-4 h-4 text-forest-700 shrink-0" />
            ) : (
              <CheckCircle2 className="w-4 h-4 text-forest-600 shrink-0" />
            )}
            <span className="flex-1">{t.message}</span>
            <button onClick={() => setToasts((prev) => prev.filter((x) => x.id !== t.id))} className="opacity-60 hover:opacity-100">
              <X className="w-4 h-4" />
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  return useContext(ToastContext);
}
