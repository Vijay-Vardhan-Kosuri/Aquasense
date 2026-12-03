import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function ResidentWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-3 gap-4"><KpiStatCard label="Meter Reading" value={`${kpis.current_meter_reading ?? 0} L`} /><KpiStatCard label="Estimated Bill" value={kpis.estimated_water_bill ?? 0} /><KpiStatCard label="Supply Window" value={kpis.supply_schedule ?? "Daily"} /></div>;
}
