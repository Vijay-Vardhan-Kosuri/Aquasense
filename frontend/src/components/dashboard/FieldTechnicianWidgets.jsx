import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function FieldTechnicianWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-3 gap-4"><KpiStatCard label="Assigned Tasks" value={kpis.assigned_tasks ?? 0} /><KpiStatCard label="Faulty Meters" value={kpis.faulty_meters ?? 0} /><KpiStatCard label="Completed Orders" value={kpis.completed_work_orders ?? 0} /></div>;
}
