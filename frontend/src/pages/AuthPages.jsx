import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft, Droplets, Lock, Mail, UserCheck } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

const DEMO_ROLES = [
  { label: "Super Admin", email: "superadmin@aquasense.org" },
  { label: "Water Authority Admin", email: "authority@aquasense.org" },
  { label: "Zone Manager", email: "zonemanager@aquasense.org" },
  { label: "Field Engineer", email: "engineer@aquasense.org" },
  { label: "Field Technician", email: "technician@aquasense.org" },
  { label: "Data Analyst", email: "analyst@aquasense.org" },
  { label: "Resident User", email: "resident@aquasense.org" },
  { label: "Auditor (Read-Only)", email: "auditor@aquasense.org" },
];

export function LoginPage() {
  const { login } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const u = await login(email, password);
      showToast(`Welcome back, ${u.full_name}`);
      navigate("/dashboard");
    } catch (err) {
      showToast(err.response?.data?.non_field_errors?.[0] || err.response?.data?.detail || "Invalid credentials", "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-cream flex flex-col justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full mx-auto">
        <Link to="/" className="inline-flex items-center gap-2 text-sm text-forest-800 hover:underline mb-6">
          <ArrowLeft className="w-4 h-4" /> Back to AquaSense Home
        </Link>
        <div className="bg-white rounded-3xl p-8 border border-cream-border shadow-md">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-11 h-11 rounded-xl bg-forest-900 text-cream flex items-center justify-center">
              <Droplets className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-serif text-2xl font-bold text-forest-900">Sign In to AquaSense</h1>
              <p className="text-xs text-olive">Role-based water intelligence access</p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-forest-900 mb-1.5">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-olive absolute left-3.5 top-3.5" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@aquasense.org"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm focus:outline-none focus:border-forest-700"
                />
              </div>
            </div>
            <div>
              <label className="block text-xs font-semibold text-forest-900 mb-1.5">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-olive absolute left-3.5 top-3.5" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm focus:outline-none focus:border-forest-700"
                />
              </div>
            </div>
            <button
              type="submit"
              disabled={submitting}
              className="w-full py-3 rounded-xl bg-forest-900 text-cream font-semibold text-sm hover:bg-forest-800 transition disabled:opacity-60"
            >
              {submitting ? "Authenticating..." : "Sign In"}
            </button>
          </form>

          <div className="mt-6 pt-5 border-t border-cream-border">
            <p className="text-xs font-semibold text-olive mb-2.5 flex items-center gap-1.5">
              <UserCheck className="w-3.5 h-3.5" /> Quick-Select Seeded Role Email (Dev Demo)
            </p>
            <div className="flex flex-wrap gap-1.5">
              {DEMO_ROLES.map((r) => (
                <button
                  key={r.email}
                  type="button"
                  onClick={() => setEmail(r.email)}
                  className="px-2.5 py-1 rounded-lg bg-cream-soft hover:bg-forest-100 text-[11px] font-medium text-forest-900 border border-cream-border transition"
                >
                  {r.label}
                </button>
              ))}
            </div>
            <p className="text-xs text-olive mt-4 text-center">
              Resident household user?{" "}
              <Link to="/register" className="text-forest-800 font-semibold hover:underline">
                Register account
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export function RegisterPage() {
  const { registerResident } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [orgs, setOrgs] = useState([]);
  const [zones, setZones] = useState([]);
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone_number: "",
    password: "",
    organization: "",
    assigned_zone: "",
  });

  useEffect(() => {
    api.get("/organizations/?public=1").then((r) => setOrgs(r.data.results || r.data || [])).catch(() => {});
    api.get("/zones/?public=1").then((r) => setZones(r.data.results || r.data || [])).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await registerResident({
        ...form,
        organization: form.organization || null,
        assigned_zone: form.assigned_zone || null,
      });
      showToast("Resident account registered successfully!");
      navigate("/dashboard");
    } catch (err) {
      const msg = Object.values(err.response?.data || {}).flat().join(" ") || "Registration failed";
      showToast(msg, "error");
    }
  };

  return (
    <div className="min-h-screen bg-cream flex flex-col justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full mx-auto">
        <Link to="/" className="inline-flex items-center gap-2 text-sm text-forest-800 hover:underline mb-6">
          <ArrowLeft className="w-4 h-4" /> Back to AquaSense Home
        </Link>
        <div className="bg-white rounded-3xl p-8 border border-cream-border shadow-md">
          <h1 className="font-serif text-2xl font-bold text-forest-900 mb-1">Resident Registration</h1>
          <p className="text-xs text-olive mb-6">Monitor household water usage, supply windows, and complaints.</p>
          <form onSubmit={handleSubmit} className="space-y-4">
            <input
              type="text"
              required
              placeholder="Full Name"
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full px-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm"
            />
            <input
              type="email"
              required
              placeholder="Email Address"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="w-full px-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm"
            />
            <input
              type="text"
              placeholder="Phone Number"
              value={form.phone_number}
              onChange={(e) => setForm({ ...form, phone_number: e.target.value })}
              className="w-full px-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm"
            />
            <select
              value={form.organization}
              onChange={(e) => setForm({ ...form, organization: e.target.value })}
              className="w-full px-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm"
            >
              <option value="">Select Water Authority (Optional)</option>
              {orgs.map((o) => (
                <option key={o.id} value={o.id}>{o.name}</option>
              ))}
            </select>
            <select
              value={form.assigned_zone}
              onChange={(e) => setForm({ ...form, assigned_zone: e.target.value })}
              className="w-full px-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm"
            >
              <option value="">Select Distribution Zone (Optional)</option>
              {zones.map((z) => (
                <option key={z.id} value={z.id}>{z.name}</option>
              ))}
            </select>
            <input
              type="password"
              required
              placeholder="Password (min 8 characters)"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="w-full px-4 py-2.5 rounded-xl bg-cream border border-cream-border text-sm"
            />
            <button
              type="submit"
              className="w-full py-3 rounded-xl bg-forest-900 text-cream font-semibold text-sm hover:bg-forest-800 transition"
            >
              Create Resident Account
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
