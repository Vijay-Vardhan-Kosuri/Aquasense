import React, { useEffect, useState } from "react";
import { MessageSquarePlus, Wrench } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export default function ComplaintsAndWorkOrdersPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const [complaints, setComplaints] = useState([]);
  const [workOrders, setWorkOrders] = useState([]);
  const [localities, setLocalities] = useState([]);
  const [form, setForm] = useState({ category: "water_leakage", subject: "", description: "", locality: "" });

  const loadAll = () => {
    api.get("/complaints/").then((r) => setComplaints(r.data.results || r.data || [])).catch(() => {});
    api.get("/work-orders/").then((r) => setWorkOrders(r.data.results || r.data || [])).catch(() => {});
    api.get("/localities/").then((r) => {
      const list = r.data.results || r.data || [];
      setLocalities(list);
      if (list.length > 0 && !form.locality) setForm((p) => ({ ...p, locality: list[0].id }));
    }).catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, []);

  const submitComplaint = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post("/complaints/", form);
      showToast(`Complaint ${res.data.ticket_number} submitted.`);
      setForm({ ...form, subject: "", description: "" });
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Submission failed", "error");
    }
  };

  const resolveComplaint = async (id) => {
    try {
      await api.post(`/complaints/${id}/resolve/`, { resolution_notes: "Field team inspected and resolved the reported issue." });
      showToast("Complaint marked resolved & resident notified.");
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Action failed", "error");
    }
  };

  const completeWorkOrder = async (id) => {
    try {
      await api.post(`/work-orders/${id}/complete/`, { field_notes: "Task completed and verified on site." });
      showToast("Work order completed.");
      loadAll();
    } catch (err) {
      showToast(err.response?.data?.detail || "Action failed", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-serif text-2xl font-bold text-forest-900">Community Complaints &amp; Field Work Orders</h1>
        <p className="text-sm text-olive">Submit water supply/leakage complaints, dispatch technicians, and track resolution.</p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        {hasPermission("complaints.submit") && (
          <form onSubmit={submitComplaint} className="lg:col-span-4 bg-white rounded-2xl p-5 border border-cream-border shadow-sm space-y-3 h-fit">
            <h2 className="font-serif text-base font-bold text-forest-900 flex items-center gap-2">
              <MessageSquarePlus className="w-4 h-4 text-forest-700" /> Report Water Issue
            </h2>
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="w-full px-3 py-2 rounded-xl bg-cream border border-cream-border text-xs">
              <option value="water_leakage">Water Leakage</option>
              <option value="no_water_supply">No Water Supply</option>
              <option value="low_pressure">Low Water Pressure</option>
              <option value="damaged_meter">Damaged Water Meter</option>
              <option value="contaminated_water">Contaminated Water</option>
              <option value="unexpected_consumption">Unexpected Consumption / Bill</option>
            </select>
            <select value={form.locality} onChange={(e) => setForm({ ...form, locality: e.target.value })} className="w-full px-3 py-2 rounded-xl bg-cream border border-cream-border text-xs">
              {localities.map((l) => (
                <option key={l.id} value={l.id}>{l.name}</option>
              ))}
            </select>
            <input
              type="text"
              required
              placeholder="Subject"
              value={form.subject}
              onChange={(e) => setForm({ ...form, subject: e.target.value })}
              className="w-full px-3 py-2 rounded-xl bg-cream border border-cream-border text-xs"
            />
            <textarea
              rows={3}
              required
              placeholder="Describe location and issue details..."
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="w-full px-3 py-2 rounded-xl bg-cream border border-cream-border text-xs"
            />
            <button type="submit" className="w-full py-2.5 rounded-xl bg-forest-900 text-cream text-xs font-semibold hover:bg-forest-800">
              Submit Complaint
            </button>
          </form>
        )}

        <div className={`${hasPermission("complaints.submit") ? "lg:col-span-8" : "lg:col-span-12"} space-y-6`}>
          <div className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm">
            <h2 className="font-serif text-lg font-bold text-forest-900 mb-3">Complaints</h2>
            <div className="space-y-3">
              {complaints.length === 0 ? (
                <p className="text-xs text-olive">No complaints recorded in your scope.</p>
              ) : (
                complaints.map((c) => (
                  <div key={c.id} className="p-4 rounded-xl bg-cream border border-cream-border flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div>
                      <p className="text-xs font-bold text-forest-900">{c.ticket_number} • {c.subject}</p>
                      <p className="text-xs text-olive mt-0.5">{c.category.replace("_", " ")} • {c.locality_name} • Status: <strong className="text-forest-900">{c.status}</strong></p>
                      <p className="text-xs text-olive mt-1">{c.description}</p>
                    </div>
                    {hasPermission("complaints.manage") && !["resolved", "closed"].includes(c.status) && (
                      <button onClick={() => resolveComplaint(c.id)} className="px-3 py-1.5 rounded-lg bg-forest-900 text-cream text-xs font-semibold shrink-0">
                        Resolve
                      </button>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>

          {workOrders.length > 0 && (
            <div className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm">
              <h2 className="font-serif text-lg font-bold text-forest-900 mb-3 flex items-center gap-2">
                <Wrench className="w-4 h-4 text-forest-700" /> Field Work Orders
              </h2>
              <div className="space-y-3">
                {workOrders.map((wo) => (
                  <div key={wo.id} className="p-4 rounded-xl bg-cream border border-cream-border flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div>
                      <p className="text-xs font-bold text-forest-900">{wo.order_code} • {wo.title}</p>
                      <p className="text-xs text-olive mt-0.5">Zone: {wo.zone_name} • Assigned: {wo.assigned_to_name || "Unassigned"} • Status: <strong>{wo.status}</strong></p>
                    </div>
                    {hasPermission("workorders.execute") && wo.status !== "completed" && (
                      <button onClick={() => completeWorkOrder(wo.id)} className="px-3 py-1.5 rounded-lg bg-forest-700 text-white text-xs font-semibold shrink-0">
                        Mark Completed
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
