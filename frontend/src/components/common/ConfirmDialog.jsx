import React from "react";
export default function ConfirmDialog({ open, title, onConfirm, onCancel }) {
  if (!open) return null;
  return <div className="fixed inset-0 z-50 bg-forest-950/40 flex items-center justify-center"><div className="bg-white rounded-2xl p-6 max-w-sm w-full"><h3 className="font-serif font-bold text-forest-900">{title}</h3><div className="flex justify-end gap-2 mt-4"><button onClick={onCancel} className="px-3 py-1.5 rounded-lg border text-xs">Cancel</button><button onClick={onConfirm} className="px-3 py-1.5 rounded-lg bg-forest-900 text-cream text-xs">Confirm</button></div></div></div>;
}
