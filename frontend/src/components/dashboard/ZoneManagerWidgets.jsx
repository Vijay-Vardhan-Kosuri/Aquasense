import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function ZoneManagerWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-3 gap-4"><KpiStatCard label="Assigned Localities" value={kpis.assigned_localities ?? 0} /><KpiStatCard label="Active Meters" value={kpis.active_meters ?? 0} /><KpiStatCard label="Pending Work Orders" value={kpis.pending_maintenance ?? 0} /></div>;
}
