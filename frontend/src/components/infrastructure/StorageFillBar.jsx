import React from "react";
export default function StorageFillBar({ name, fillPct = 0 }) {
  const low = fillPct < 40;
  return <div className="space-y-1"><div className="flex justify-between text-xs font-semibold"><span>{name}</span><span>{fillPct}%</span></div><div className="h-2 rounded-full bg-cream-border"><div className={`h-full rounded-full ${low ? "bg-earth-terracotta" : "bg-forest-600"}`} style={{ width: `${Math.min(fillPct, 100)}%` }} /></div></div>;
}
