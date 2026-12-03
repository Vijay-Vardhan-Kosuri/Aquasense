import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function DataAnalystWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-3 gap-4"><KpiStatCard label="Quality Score" value={`${kpis.data_quality_score_pct ?? 100}%`} /><KpiStatCard label="Anomalies" value={kpis.anomalies_flagged ?? 0} /><KpiStatCard label="Forecasts" value={kpis.active_forecasts ?? 0} /></div>;
}
