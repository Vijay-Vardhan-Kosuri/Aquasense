import React, { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { RefreshCw, TrendingUp } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export default function AnalyticsAndForecastingPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const [granularity, setGranularity] = useState("daily");
  const [analytics, setAnalytics] = useState(null);
  const [forecasts, setForecasts] = useState([]);

  const loadAll = () => {
    api.get(`/analytics/consumption/?granularity=${granularity}`).then((r) => setAnalytics(r.data)).catch(() => {});
    api.get("/forecasts/").then((r) => setForecasts(r.data.results || r.data || [])).catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, [granularity]);

  const triggerForecast = async () => {
    try {
      const res = await api.post("/intelligence/generate-forecasts/");
      showToast(`Forecasts refreshed (${res.data.forecasts_generated} predictions generated).`);
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Forecast trigger failed", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-serif text-2xl font-bold text-forest-900">Consumption Analytics &amp; Demand Forecasting</h1>
          <p className="text-sm text-olive">Multi-period consumption analysis, locality comparisons &amp; Gradient Boosting demand forecasts.</p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={granularity}
            onChange={(e) => setGranularity(e.target.value)}
            className="px-3.5 py-2 rounded-xl bg-white border border-cream-border text-xs font-semibold text-forest-900"
          >
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
            <option value="yearly">Yearly</option>
          </select>
          {hasPermission("pipelines.run") && (
            <button
              onClick={triggerForecast}
              className="px-4 py-2 rounded-xl bg-forest-900 text-cream text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-forest-800"
            >
              <RefreshCw className="w-3.5 h-3.5" /> Re-train Forecast Model
            </button>
          )}
        </div>
      </div>

      {/* Summary KPIs */}
      <div className="grid sm:grid-cols-3 gap-4">
        <div className="bg-white rounded-2xl p-5 border border-cream-border">
          <p className="text-xs uppercase text-olive font-semibold">Total Consumption</p>
          <p className="font-serif text-2xl font-bold text-forest-900 mt-1">
            {Number(analytics?.summary?.total_consumption_liters || 0).toLocaleString()} L
          </p>
        </div>
        <div className="bg-white rounded-2xl p-5 border border-cream-border">
          <p className="text-xs uppercase text-olive font-semibold">Average Record Usage</p>
          <p className="font-serif text-2xl font-bold text-forest-900 mt-1">
            {Number(analytics?.summary?.average_daily_record_liters || 0).toLocaleString()} L
          </p>
        </div>
        <div className="bg-white rounded-2xl p-5 border border-cream-border">
          <p className="text-xs uppercase text-olive font-semibold">Wastage Indicator</p>
          <p className="font-serif text-2xl font-bold text-earth-terracotta mt-1">
            {Number(analytics?.summary?.wastage_indicator_liters || 0).toLocaleString()} L
          </p>
        </div>
      </div>

      {/* Charts */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-4">Consumption vs. Wastage ({granularity})</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics?.series || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2DCCB" />
                <XAxis dataKey="period" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="total_liters" name="Consumed (L)" fill="#2D6A4F" radius={[4, 4, 0, 0]} />
                <Bar dataKey="wastage_liters" name="Excess / Wastage (L)" fill="#B5651D" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-4 flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-forest-700" /> Demand Forecast Horizon
          </h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={forecasts.filter((f) => f.horizon !== "next_month").slice(0, 14)}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2DCCB" />
                <XAxis dataKey="target_date" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="predicted_consumption_liters" name="Predicted (L)" stroke="#1B4332" strokeWidth={2.5} />
                <Line type="monotone" dataKey="historical_baseline_liters" name="Baseline (L)" stroke="#6B705C" strokeDasharray="4 4" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Forecast Evaluation Table */}
      <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
        <h2 className="font-serif text-lg font-bold text-forest-900 mb-4">Model Forecasts &amp; Accuracy Metrics</h2>
        <table className="w-full text-xs text-left">
          <thead className="uppercase text-olive border-b border-cream-border">
            <tr>
              <th className="py-2.5">Zone</th>
              <th className="py-2.5">Horizon</th>
              <th className="py-2.5">Target Date</th>
              <th className="py-2.5">Predicted (L)</th>
              <th className="py-2.5">MAE / RMSE / R²</th>
              <th className="py-2.5">Model Version</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cream-border">
            {forecasts.slice(0, 15).map((f) => (
              <tr key={f.id}>
                <td className="py-2.5 font-semibold text-forest-900">{f.zone_name}</td>
                <td className="py-2.5 capitalize">{f.horizon.replace("_", " ")}</td>
                <td className="py-2.5">{f.target_date}</td>
                <td className="py-2.5 font-bold">{Number(f.predicted_consumption_liters).toLocaleString()}</td>
                <td className="py-2.5">{f.mae} / {f.rmse} / {f.r2_score}</td>
                <td className="py-2.5">{f.model_name} ({f.model_version})</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
