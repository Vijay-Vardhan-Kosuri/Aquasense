import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle, Play, ShieldAlert } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

const RISK_STYLES = {
  critical: "bg-red-100 text-red-900",
  high: "bg-amber-100 text-earth-terracotta",
  medium: "bg-yellow-100 text-amber-900",
  low: "bg-forest-100 text-forest-800",
};

export default function LeakageAndAlertsPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const [incidents, setIncidents] = useState([]);
  const [alerts, setAlerts] = useState([]);

  const loadAll = () => {
    api.get("/leakage-incidents/").then((r) => setIncidents(r.data.results || r.data || [])).catch(() => {});
    api.get("/alerts/").then((r) => setAlerts(r.data.results || r.data || [])).catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, []);

  const triggerScan = async () => {
    try {
      const res = await api.post("/intelligence/detect-anomalies/");
      showToast(`Isolation Forest scan evaluated ${res.data.evaluated} meters (${res.data.anomalies_detected} anomalies).`);
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Scan failed", "error");
    }
  };

  const resolveIncident = async (id, confirmed) => {
    try {
      await api.post(`/leakage-incidents/${id}/resolve/`, {
        is_confirmed_physical_leak: confirmed,
        resolution_details: confirmed ? "Physical leak repaired and pressure verified." : "Confirmed normal peak event (non-leak).",
      });
      showToast(confirmed ? "Confirmed physical leak resolved." : "Closed as non-leak usage.");
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Action denied", "error");
    }
  };

  const alertAction = async (id, act) => {
    try {
      await api.post(`/alerts/${id}/${act}/`);
      showToast(`Alert ${act}d.`);
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Alert update failed", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-serif text-2xl font-bold text-forest-900">Leakage Intelligence &amp; Alert Center</h1>
          <p className="text-sm text-olive">Isolation Forest anomaly detections, suspected vs. confirmed leaks &amp; escalations.</p>
        </div>
        {hasPermission("pipelines.run") && (
          <button
            onClick={triggerScan}
            className="px-4 py-2.5 rounded-xl bg-forest-900 text-cream text-xs font-semibold inline-flex items-center gap-2 hover:bg-forest-800"
          >
            <Play className="w-3.5 h-3.5" /> Run Isolation Forest Scan
          </button>
        )}
      </div>

      {/* Leakage Incidents */}
      <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
        <h2 className="font-serif text-lg font-bold text-forest-900 mb-4 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-earth-amber" /> Suspected &amp; Confirmed Leakage Incidents
        </h2>
        <table className="w-full text-xs text-left">
          <thead className="uppercase text-olive border-b border-cream-border">
            <tr>
              <th className="py-2.5">Code</th>
              <th className="py-2.5">Location / Meter</th>
              <th className="py-2.5">Observed / Expected</th>
              <th className="py-2.5">Score</th>
              <th className="py-2.5">Risk</th>
              <th className="py-2.5">Status</th>
              <th className="py-2.5">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cream-border">
            {incidents.map((inc) => (
              <tr key={inc.id}>
                <td className="py-3 font-semibold text-forest-900">{inc.incident_code}</td>
                <td className="py-3">
                  <div>{inc.locality_name}</div>
                  <div className="text-olive">{inc.meter_serial || inc.pipeline_code}</div>
                </td>
                <td className="py-3 font-medium">
                  {inc.observed_consumption_liters}L / {inc.expected_consumption_liters}L
                </td>
                <td className="py-3">{inc.anomaly_score}</td>
                <td className="py-3">
                  <span className={`px-2 py-0.5 rounded-full font-bold uppercase text-[10px] ${RISK_STYLES[inc.risk_classification] || ""}`}>
                    {inc.risk_classification}
                  </span>
                </td>
                <td className="py-3 capitalize">{inc.investigation_status.replace("_", " ")}</td>
                <td className="py-3">
                  {hasPermission("incidents.investigate") && !["resolved", "false_positive"].includes(inc.investigation_status) && (
                    <div className="flex gap-1.5">
                      <button
                        onClick={() => resolveIncident(inc.id, true)}
                        className="px-2.5 py-1 rounded-lg bg-forest-700 text-white font-semibold hover:bg-forest-800"
                      >
                        Confirm &amp; Repair
                      </button>
                      <button
                        onClick={() => resolveIncident(inc.id, false)}
                        className="px-2.5 py-1 rounded-lg bg-cream-soft text-forest-900 font-semibold border border-cream-border"
                      >
                        Non-Leak
                      </button>
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Operational Alerts */}
      <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
        <h2 className="font-serif text-lg font-bold text-forest-900 mb-4 flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 text-earth-terracotta" /> Operational Alerts &amp; Escalation History
        </h2>
        <div className="space-y-3">
          {alerts.map((a) => (
            <div key={a.id} className="p-4 rounded-xl bg-cream border border-cream-border flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${RISK_STYLES[a.severity] || ""}`}>
                    {a.severity}
                  </span>
                  <span className="text-xs font-bold text-forest-900">{a.alert_code} • {a.location_label}</span>
                  {a.is_resolved && (
                    <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-forest-700">
                      <CheckCircle className="w-3.5 h-3.5" /> Resolved
                    </span>
                  )}
                </div>
                <p className="text-xs text-olive mt-1">{a.description}</p>
              </div>
              {hasPermission("alerts.manage") && !a.is_resolved && (
                <div className="flex gap-2 shrink-0">
                  {!a.is_acknowledged && (
                    <button onClick={() => alertAction(a.id, "acknowledge")} className="px-3 py-1.5 rounded-lg bg-white border border-cream-border text-xs font-semibold">
                      Acknowledge
                    </button>
                  )}
                  <button onClick={() => alertAction(a.id, "escalate")} className="px-3 py-1.5 rounded-lg bg-earth-amber text-white text-xs font-semibold">
                    Escalate
                  </button>
                  <button onClick={() => alertAction(a.id, "resolve")} className="px-3 py-1.5 rounded-lg bg-forest-900 text-cream text-xs font-semibold">
                    Resolve
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
