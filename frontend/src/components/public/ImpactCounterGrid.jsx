import React from "react";

export default function ImpactCounterGrid({ metrics = [] }) {
  return (
    <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4">
      {metrics.map((m) => (
        <div key={m.label} className="rounded-2xl bg-forest-800 p-5 border border-forest-700 text-cream">
          <p className="text-xs uppercase tracking-wider opacity-80">{m.label}</p>
          <p className="font-serif text-2xl font-bold mt-2">{Number(m.value || 0).toLocaleString()}</p>
        </div>
      ))}
    </div>
  );
}

export const formatMetric = (val) => Number(val ?? 0).toLocaleString();
