import React from "react";
const MAP = { critical: "bg-red-100 text-red-900", high: "bg-amber-100 text-earth-terracotta", medium: "bg-yellow-100 text-amber-900", low: "bg-forest-100 text-forest-800" };
export default function RiskSeverityPill({ level = "low" }) {
  return <span className={`px-2 py-0.5 rounded-full text-[11px] font-bold uppercase ${MAP[level] || MAP.low}`}>{level}</span>;
}
