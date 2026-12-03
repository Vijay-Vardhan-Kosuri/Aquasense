import React from "react";
export default function GranularitySelector({ value, onChange }) {
  return <select value={value} onChange={(e) => onChange(e.target.value)} className="px-3 py-2 rounded-xl bg-white border border-cream-border text-xs font-semibold"><option value="daily">Daily</option><option value="weekly">Weekly</option><option value="monthly">Monthly</option><option value="yearly">Yearly</option></select>;
}
