import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function AuthorityWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-3 gap-4"><KpiStatCard label="Supplied (kL)" value={kpis.total_water_supplied_kl ?? 0} /><KpiStatCard label="Efficiency" value={`${kpis.distribution_efficiency_pct ?? 0}%`} /><KpiStatCard label="Pending Complaints" value={kpis.pending_complaints ?? 0} /></div>;
}
