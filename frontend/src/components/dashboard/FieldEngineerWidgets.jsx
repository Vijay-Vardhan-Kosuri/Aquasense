import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function FieldEngineerWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-3 gap-4"><KpiStatCard label="Assigned Incidents" value={kpis.assigned_incidents ?? 0} /><KpiStatCard label="Pending Inspections" value={kpis.pending_inspections ?? 0} /><KpiStatCard label="Completed" value={kpis.completed_inspections ?? 0} /></div>;
}
