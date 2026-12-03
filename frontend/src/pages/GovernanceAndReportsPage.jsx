import React, { useEffect, useState } from "react";
import { Download, Shield, Users } from "lucide-react";
import api, { downloadAuthorizedFile } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

const REPORTS = [
  { id: "household_consumption", label: "Household Consumption Report" },
  { id: "locality_consumption", label: "Locality Consumption Report" },
  { id: "leakage_incidents", label: "Leakage Incident Report" },
  { id: "water_distribution", label: "Water Distribution Report" },
  { id: "demand_forecasting", label: "Demand Forecasting Report" },
  { id: "pipeline_performance", label: "Pipeline Performance Report" },
  { id: "data_quality", label: "Data Quality Report" },
  { id: "data_ingestion", label: "Data Ingestion Report" },
  { id: "maintenance", label: "Maintenance Report" },
];

export default function GovernanceAndReportsPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const [users, setUsers] = useState([]);
  const [logs, setLogs] = useState([]);

  const loadAll = () => {
    if (hasPermission("users.manage")) {
      api.get("/users/").then((r) => setUsers(r.data.results || r.data || [])).catch(() => {});
    }
    if (hasPermission("audit.view")) {
      api.get("/audit-logs/").then((r) => setLogs(r.data.results || r.data || [])).catch(() => {});
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const toggleUser = async (id) => {
    try {
      await api.post(`/users/${id}/toggle_active/`);
      showToast("User activation status updated.");
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Action failed", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-serif text-2xl font-bold text-forest-900">Reports, RBAC Governance &amp; Audit Trails</h1>
        <p className="text-sm text-olive">Role-scoped CSV/Excel analytical exports, user access control, and immutable audit logs.</p>
      </div>

      {hasPermission("reports.export") && (
        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-4">Authorized Report Exports</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {REPORTS.map((rep) => (
              <div key={rep.id} className="p-4 rounded-xl bg-cream border border-cream-border flex flex-col justify-between gap-3">
                <p className="text-sm font-semibold text-forest-900">{rep.label}</p>
                <div className="flex gap-2">
                  <button
                    onClick={() => downloadAuthorizedFile(`/reports/export/?type=${rep.id}&format=csv`, `aquasense_${rep.id}.csv`)}
                    className="flex-1 py-1.5 rounded-lg bg-white border border-cream-border text-xs font-semibold text-forest-900 hover:bg-forest-50 inline-flex items-center justify-center gap-1"
                  >
                    <Download className="w-3.5 h-3.5" /> CSV
                  </button>
                  <button
                    onClick={() => downloadAuthorizedFile(`/reports/export/?type=${rep.id}&format=xlsx`, `aquasense_${rep.id}.xlsx`)}
                    className="flex-1 py-1.5 rounded-lg bg-forest-900 text-cream text-xs font-semibold hover:bg-forest-800 inline-flex items-center justify-center gap-1"
                  >
                    <Download className="w-3.5 h-3.5" /> Excel
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {hasPermission("users.manage") && (
        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-4 flex items-center gap-2">
            <Users className="w-4 h-4 text-forest-700" /> Managed Users
          </h2>
          <table className="w-full text-xs text-left">
            <thead className="uppercase text-olive border-b border-cream-border">
              <tr>
                <th className="py-2">Name</th>
                <th className="py-2">Email</th>
                <th className="py-2">Role</th>
                <th className="py-2">Organization</th>
                <th className="py-2">Status</th>
                <th className="py-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-border">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-2.5 font-semibold text-forest-900">{u.full_name}</td>
                  <td className="py-2.5">{u.email}</td>
                  <td className="py-2.5">{u.role_code}</td>
                  <td className="py-2.5">{u.organization_name || "Global"}</td>
                  <td className="py-2.5">{u.is_active ? "Active" : "Deactivated"}</td>
                  <td className="py-2.5">
                    <button onClick={() => toggleUser(u.id)} className="px-2.5 py-1 rounded-lg bg-cream-soft border border-cream-border font-semibold">
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {hasPermission("audit.view") && (
        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-4 flex items-center gap-2">
            <Shield className="w-4 h-4 text-forest-700" /> Security &amp; Operational Audit Trail
          </h2>
          <table className="w-full text-xs text-left">
            <thead className="uppercase text-olive border-b border-cream-border">
              <tr>
                <th className="py-2">Actor</th>
                <th className="py-2">Role</th>
                <th className="py-2">Action</th>
                <th className="py-2">Resource</th>
                <th className="py-2">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-border">
              {logs.slice(0, 15).map((log) => (
                <tr key={log.id}>
                  <td className="py-2.5 font-semibold text-forest-900">{log.actor_email || "System"}</td>
                  <td className="py-2.5">{log.actor_role}</td>
                  <td className="py-2.5"><span className="px-2 py-0.5 rounded bg-forest-50 text-forest-800 font-semibold">{log.action}</span></td>
                  <td className="py-2.5">{log.resource_type} #{log.resource_id}</td>
                  <td className="py-2.5">{new Date(log.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
