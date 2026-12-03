import React from "react";
import KpiStatCard from "./KpiStatCard";
export default function AuditorWidgets({ kpis = {} }) {
  return <div className="grid sm:grid-cols-3 gap-4"><KpiStatCard label="Audit Events" value={kpis.audit_events ?? 0} /><KpiStatCard label="Pipeline Runs" value={kpis.pipeline_executions ?? 0} /><KpiStatCard label="Quality Score" value={`${kpis.data_quality_score_pct ?? 100}%`} /></div>;
}
