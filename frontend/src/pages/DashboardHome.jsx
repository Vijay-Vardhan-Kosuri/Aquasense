import React, { useEffect, useState } from "react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Activity, Droplets, Gauge, ShieldCheck } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

const KPI_LABELS = {
  total_organizations: "Organizations",
  total_households: "Total Households",
  total_water_meters: "Active & Tracked Meters",
  total_localities: "Localities",
  total_consumption_kl: "Total Consumption (kL)",
  active_leakage_incidents: "Active Leakage Incidents",
  critical_alerts: "Critical Alerts",
  latest_pipeline_status: "Latest ETL Status",
  total_water_supplied_kl: "Water Supplied (kL)",
  distribution_efficiency_pct: "Distribution Efficiency (%)",
  active_infrastructure: "Infrastructure Assets",
  leakage_incidents: "Leakage Incidents",
  pending_complaints: "Pending Complaints",
  assigned_localities: "Assigned Localities",
  registered_households: "Registered Households",
  active_meters: "Active Meters",
  assigned_engineers: "Assigned Engineers",
  pending_maintenance: "Pending Work Orders",
  assigned_incidents: "Assigned Leak Incidents",
  pending_inspections: "Pending Inspections",
  pipelines_monitored: "Pipelines Monitored",
  completed_inspections: "Completed Inspections",
  assigned_tasks: "Assigned Work Orders",
  pending_meter_readings: "Meters to Read",
  faulty_meters: "Faulty Meters",
  completed_work_orders: "Completed Work Orders",
  ingestion_jobs: "Ingestion Jobs",
  data_quality_score_pct: "Data Quality Score (%)",
  missing_records: "Missing Values Flagged",
  duplicate_records: "Duplicates Blocked",
  pipeline_runs: "Medallion ETL Runs",
  anomalies_flagged: "Anomalies Flagged",
  active_forecasts: "Generated Forecasts",
  household_account: "Household Account",
  current_meter_reading: "Current Meter Reading (L)",
  total_consumption_liters: "Total Usage (L)",
  estimated_water_bill: "Estimated Bill",
  supply_schedule: "Supply Window",
  open_complaints: "Open Complaints",
  unread_notifications: "Unread Alerts",
  audit_events: "Audit Trail Events",
  maintenance_records: "Maintenance Logs",
  pipeline_executions: "Pipeline Executions",
  open_incidents: "Open Incidents",
};

export default function DashboardHome() {
  const { user } = useAuth();
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/dashboard/summary/")
      .then((res) => setSummary(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="p-8 text-center text-olive">Loading role-specific intelligence dashboard...</div>;
  }

  const kpis = Object.entries(summary?.kpis || {});
  const trend = summary?.consumption_trend || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-serif text-2xl sm:text-3xl font-bold text-forest-900">
            Welcome, {user?.full_name}
          </h1>
          <p className="text-sm text-olive mt-1">
            Role workspace: <span className="font-semibold text-forest-800">{user?.role_code?.replaceAll("_", " ")}</span>
            {user?.organization_name ? ` • ${user.organization_name}` : ""}
            {user?.assigned_zone_name ? ` • ${user.assigned_zone_name}` : ""}
          </p>
        </div>
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-white border border-cream-border text-xs font-medium text-forest-800">
          <ShieldCheck className="w-4 h-4 text-forest-600" /> RBAC Scoped Live View
        </div>
      </div>

      {/* Role KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map(([key, value], idx) => (
          <div key={key} className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-olive">
                {KPI_LABELS[key] || key.replaceAll("_", " ")}
              </span>
              {idx % 3 === 0 ? (
                <Droplets className="w-4 h-4 text-forest-600" />
              ) : idx % 3 === 1 ? (
                <Activity className="w-4 h-4 text-earth-amber" />
              ) : (
                <Gauge className="w-4 h-4 text-forest-700" />
              )}
            </div>
            <p className="font-serif text-2xl font-bold text-forest-900 mt-2 break-words">
              {typeof value === "number" ? value.toLocaleString() : String(value)}
            </p>
          </div>
        ))}
      </div>

      {/* Consumption Trend Chart */}
      <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="font-serif text-lg font-bold text-forest-900">Water Consumption &amp; Wastage Trend</h2>
            <p className="text-xs text-olive">Daily aggregated volume (Liters) across your authorized scope</p>
          </div>
        </div>
        <div className="h-72">
          {trend.length === 0 ? (
            <div className="h-full flex items-center justify-center text-sm text-olive">
              No consumption trend records found in your scope yet.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2DCCB" />
                <XAxis dataKey="period_date" tick={{ fontSize: 11, fill: "#6B705C" }} />
                <YAxis tick={{ fontSize: 11, fill: "#6B705C" }} />
                <Tooltip />
                <Area type="monotone" dataKey="total_liters" name="Total Consumption (L)" stroke="#1B4332" fill="#52B788" fillOpacity={0.3} />
                <Area type="monotone" dataKey="wastage_liters" name="Wastage Indicator (L)" stroke="#B5651D" fill="#D97706" fillOpacity={0.25} />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  );
}
