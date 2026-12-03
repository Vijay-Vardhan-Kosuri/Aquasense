import React from "react";
export default function SupplyScheduleCard({ locality, windowText, status = "adequate" }) {
  return <div className="p-4 rounded-xl bg-white border border-cream-border"><p className="font-serif font-bold text-sm text-forest-900">{locality}</p><p className="text-xs text-olive mt-1">{windowText} ({status})</p></div>;
}
