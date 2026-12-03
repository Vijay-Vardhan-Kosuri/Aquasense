import React, { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Bell,
  ChevronLeft,
  ChevronRight,
  ClipboardList,
  Database,
  Droplets,
  FileSpreadsheet,
  Gauge,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  Shield,
  TrendingUp,
  User as UserIcon,
  Wrench,
  X,
} from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

const ROLE_LABELS = {
  super_admin: "Super Admin",
  water_authority_admin: "Water Authority Admin",
  zone_manager: "Zone Manager",
  field_engineer: "Field Engineer",
  field_technician: "Field Technician",
  data_analyst: "Data Analyst",
  resident: "Resident User",
  auditor: "Auditor (Read-Only)",
};

export default function DashboardLayout() {
  const { user, logout, hasPermission } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState([]);

  useEffect(() => {
    api
      .get("/notifications/")
      .then((res) => setNotifications(res.data.results || res.data || []))
      .catch(() => {});
  }, [location.pathname]);

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  const markAllRead = async () => {
    await api.post("/notifications/mark_all_read/");
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
  };

  const navItems = [
    { to: "/dashboard", label: "Overview", icon: LayoutDashboard, show: true },
    { to: "/dashboard/infrastructure", label: "Network & Map", icon: Map, show: hasPermission("infrastructure.view") },
    { to: "/dashboard/readings", label: "Meters & Ingestion", icon: Gauge, show: hasPermission("readings.view") },
    { to: "/dashboard/analytics", label: "Consumption & Forecast", icon: TrendingUp, show: hasPermission("analytics.view") || hasPermission("readings.view") },
    { to: "/dashboard/leakage", label: "Leakage & Alerts", icon: Activity, show: hasPermission("incidents.view") || hasPermission("alerts.view") },
    { to: "/dashboard/pipelines", label: "Data & ETL Quality", icon: Database, show: hasPermission("pipelines.view") },
    { to: "/dashboard/operations", label: "Complaints & Work Orders", icon: Wrench, show: hasPermission("complaints.submit") || hasPermission("workorders.execute") || hasPermission("complaints.manage") },
    { to: "/dashboard/reports", label: "Reports & Governance", icon: FileSpreadsheet, show: hasPermission("reports.export") || hasPermission("users.manage") || hasPermission("audit.view") },
  ].filter((item) => item.show);

  const pathParts = location.pathname.split("/").filter(Boolean);

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-cream flex text-forest-950">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 bg-forest-900 text-cream flex flex-col transition-all duration-200 ${
          collapsed ? "w-20" : "w-64"
        } ${mobileOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}`}
      >
        <div className="h-16 px-4 flex items-center justify-between border-b border-forest-800">
          <Link to="/" className="flex items-center gap-2.5 overflow-hidden">
            <div className="w-9 h-9 rounded-xl bg-forest-600 text-white flex items-center justify-center shrink-0">
              <Droplets className="w-5 h-5" />
            </div>
            {!collapsed && (
              <div>
                <span className="font-serif font-bold text-lg text-white leading-none block">AquaSense</span>
                <span className="text-[10px] uppercase tracking-widest text-forest-100/70">Operations</span>
              </div>
            )}
          </Link>
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="hidden lg:flex p-1.5 rounded-lg hover:bg-forest-800 text-cream/70"
            title="Toggle sidebar"
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
          <button onClick={() => setMobileOpen(false)} className="lg:hidden p-1.5 text-cream/80">
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/dashboard"}
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition ${
                    isActive
                      ? "bg-forest-700 text-white shadow-sm"
                      : "text-cream/80 hover:bg-forest-800 hover:text-white"
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </NavLink>
            );
          })}
        </nav>

        <div className="p-3 border-t border-forest-800">
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-cream/80 hover:bg-forest-800 hover:text-white transition"
          >
            <LogOut className="w-4 h-4 shrink-0" />
            {!collapsed && <span>Sign Out</span>}
          </button>
        </div>
      </aside>

      {/* Main content area */}
      <div className={`flex-1 flex flex-col min-w-0 transition-all duration-200 ${collapsed ? "lg:ml-20" : "lg:ml-64"}`}>
        {/* Top bar */}
        <header className="sticky top-0 z-30 h-16 bg-white/90 backdrop-blur border-b border-cream-border px-4 sm:px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-lg bg-cream border border-cream-border"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-2 text-xs text-olive">
              <span className="font-semibold text-forest-900">AquaSense</span>
              {pathParts.map((part, idx) => (
                <React.Fragment key={idx}>
                  <span>/</span>
                  <span className="capitalize">{part.replace("-", " ")}</span>
                </React.Fragment>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-3 relative">
            <span className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-forest-50 border border-forest-100 text-xs font-semibold text-forest-800">
              <Shield className="w-3.5 h-3.5" />
              {ROLE_LABELS[user?.role_code] || user?.role_code}
            </span>

            {/* Notification Bell */}
            <button
              onClick={() => setNotifOpen(!notifOpen)}
              className="relative p-2 rounded-xl bg-cream border border-cream-border hover:bg-cream-soft transition"
            >
              <Bell className="w-4 h-4 text-forest-900" />
              {unreadCount > 0 && (
                <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-earth-terracotta text-white text-[10px] font-bold flex items-center justify-center">
                  {unreadCount}
                </span>
              )}
            </button>

            {notifOpen && (
              <div className="absolute right-0 top-12 w-80 bg-white rounded-2xl shadow-xl border border-cream-border p-4 z-50">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold uppercase tracking-wider text-forest-900">Notifications</span>
                  {unreadCount > 0 && (
                    <button onClick={markAllRead} className="text-xs text-forest-700 font-semibold hover:underline">
                      Mark all read
                    </button>
                  )}
                </div>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {notifications.length === 0 ? (
                    <p className="text-xs text-olive py-4 text-center">No notifications yet.</p>
                  ) : (
                    notifications.slice(0, 8).map((n) => (
                      <div key={n.id} className={`p-2.5 rounded-xl border text-xs ${n.is_read ? "bg-cream/50 border-cream-border" : "bg-forest-50 border-forest-200"}`}>
                        <p className="font-semibold text-forest-900">{n.title}</p>
                        <p className="text-olive mt-0.5">{n.message}</p>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}

            <div className="flex items-center gap-2 pl-2 border-l border-cream-border">
              <div className="w-8 h-8 rounded-full bg-forest-100 text-forest-800 flex items-center justify-center">
                <UserIcon className="w-4 h-4" />
              </div>
              <div className="hidden md:block text-left">
                <p className="text-xs font-bold text-forest-900 leading-tight">{user?.full_name}</p>
                <p className="text-[11px] text-olive leading-tight">{user?.email}</p>
              </div>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
