import React from "react";
export default function KpiStatCard({ label, value, subtitle }) {
  return <div className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm"><p className="text-xs uppercase text-olive font-semibold">{label}</p><p className="font-serif text-2xl font-bold text-forest-900 mt-2">{value}</p>{subtitle && <p className="text-xs text-olive mt-1">{subtitle}</p>}</div>;
}
