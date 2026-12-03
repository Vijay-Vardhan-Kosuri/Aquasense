import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function SuperAdminWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-4 gap-4"><KpiStatCard label="Organizations" value={kpis.total_organizations ?? 0} /><KpiStatCard label="Households" value={kpis.total_households ?? 0} /><KpiStatCard label="Critical Alerts" value={kpis.critical_alerts ?? 0} /><KpiStatCard label="Pipeline" value={kpis.latest_pipeline_status ?? "idle"} /></div>;
}
