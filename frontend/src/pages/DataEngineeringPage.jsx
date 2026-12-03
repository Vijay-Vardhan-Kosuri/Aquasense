import React, { useEffect, useState } from "react";
import { Database, Play, ShieldCheck } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export default function DataEngineeringPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const [executions, setExecutions] = useState([]);
  const [quality, setQuality] = useState([]);
  const [gold, setGold] = useState([]);

  const loadAll = () => {
    api.get("/pipelines/executions/").then((r) => setExecutions(r.data.results || r.data || [])).catch(() => {});
    api.get("/pipelines/data-quality/").then((r) => setQuality(r.data.results || r.data || [])).catch(() => {});
    api.get("/analytics/gold/").then((r) => setGold(r.data.results || r.data || [])).catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, []);

  const triggerETL = async () => {
    try {
      const res = await api.post("/pipelines/run-etl/", { run_mode: "manual" });
      showToast(`Medallion ETL executed: Bronze=${res.data.bronze_rows}, Silver=${res.data.silver_rows}, Gold=${res.data.gold_rows}`);
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "ETL execution failed", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-serif text-2xl font-bold text-forest-900">Medallion ETL &amp; Data Quality Monitoring</h1>
          <p className="text-sm text-olive">Bronze (Raw) → Silver (Validated/Deduplicated) → Gold (Aggregated Warehouse) managed by Airflow DAG.</p>
        </div>
        {hasPermission("pipelines.run") && (
          <button onClick={triggerETL} className="px-4 py-2.5 rounded-xl bg-forest-900 text-cream text-xs font-semibold inline-flex items-center gap-2 hover:bg-forest-800">
            <Play className="w-3.5 h-3.5" /> Run Medallion ETL Now
          </button>
        )}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-3 flex items-center gap-2">
            <Database className="w-4 h-4 text-forest-700" /> Pipeline Executions
          </h2>
          <table className="w-full text-xs text-left">
            <thead className="uppercase text-olive border-b border-cream-border">
              <tr>
                <th className="py-2">DAG / Pipeline</th>
                <th className="py-2">Mode</th>
                <th className="py-2">B / S / G / Q</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-border">
              {executions.slice(0, 10).map((ex) => (
                <tr key={ex.id}>
                  <td className="py-2.5 font-semibold text-forest-900">{ex.pipeline_name}</td>
                  <td className="py-2.5">{ex.run_mode}</td>
                  <td className="py-2.5">{ex.bronze_rows} / {ex.silver_rows} / {ex.gold_rows} / {ex.quarantined_rows}</td>
                  <td className="py-2.5"><span className="px-2 py-0.5 rounded bg-forest-100 text-forest-800 font-semibold">{ex.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-3 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-forest-700" /> Data Quality Checks
          </h2>
          <table className="w-full text-xs text-left">
            <thead className="uppercase text-olive border-b border-cream-border">
              <tr>
                <th className="py-2">Pipeline</th>
                <th className="py-2">Checked / Valid</th>
                <th className="py-2">Missing / Dup / Bad TS</th>
                <th className="py-2">Quality %</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-border">
              {quality.slice(0, 10).map((dq) => (
                <tr key={dq.id}>
                  <td className="py-2.5 font-semibold text-forest-900">{dq.pipeline_name}</td>
                  <td className="py-2.5">{dq.total_checked} / {dq.valid_records}</td>
                  <td className="py-2.5">{dq.missing_value_count} / {dq.duplicate_count} / {dq.invalid_timestamp_count}</td>
                  <td className="py-2.5 font-bold text-forest-800">{dq.quality_score_pct}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
        <h2 className="font-serif text-lg font-bold text-forest-900 mb-3">Gold Warehouse Locality Aggregates</h2>
        <table className="w-full text-xs text-left">
          <thead className="uppercase text-olive border-b border-cream-border">
            <tr>
              <th className="py-2">Date</th>
              <th className="py-2">Zone</th>
              <th className="py-2">Locality</th>
              <th className="py-2">Households</th>
              <th className="py-2">Total (L)</th>
              <th className="py-2">Avg/HH (L)</th>
              <th className="py-2">Est. Loss (L)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cream-border">
            {gold.slice(0, 12).map((g) => (
              <tr key={g.id}>
                <td className="py-2.5">{g.agg_date}</td>
                <td className="py-2.5">{g.zone_name}</td>
                <td className="py-2.5 font-semibold text-forest-900">{g.locality_name}</td>
                <td className="py-2.5">{g.active_households}</td>
                <td className="py-2.5 font-medium">{Number(g.total_consumption_liters).toLocaleString()}</td>
                <td className="py-2.5">{g.avg_household_liters}</td>
                <td className="py-2.5 text-earth-terracotta">{g.estimated_loss_liters}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
