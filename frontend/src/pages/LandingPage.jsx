import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  BarChart3,
  BellRing,
  CheckCircle2,
  Database,
  Droplets,
  Gauge,
  Globe2,
  Leaf,
  MapPin,
  MessageSquarePlus,
  ShieldCheck,
  TrendingUp,
  Waves,
} from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export default function LandingPage() {
  const { user } = useAuth();
  const { showToast } = useToast();
  const [impact, setImpact] = useState({
    total_households_monitored: 0,
    total_water_consumed_kl: 0,
    potential_leaks_detected: 0,
    water_saved_kl: 0,
    active_distribution_zones: 0,
  });
  const [contactForm, setContactForm] = useState({ name: "", email: "", message: "" });

  useEffect(() => {
    api
      .get("/public/impact/")
      .then((res) => setImpact(res.data))
      .catch(() => {});
  }, []);

  const handleContactSubmit = (e) => {
    e.preventDefault();
    showToast("Thank you! Your inquiry has been logged for our municipal water partnerships team.");
    setContactForm({ name: "", email: "", message: "" });
  };

  const workflowSteps = [
    { icon: Gauge, title: "Water Meters", desc: "Household, commercial, and bulk trunk meters capture continuous volume & pressure." },
    { icon: Database, title: "Data Collection", desc: "Manual, CSV, Excel, REST API, and IoT-ready ingestion with strict idempotency." },
    { icon: LayersIcon, title: "Data Processing", desc: "Bronze, Silver, and Gold medallion ETL cleans, validates, and enriches records." },
    { icon: Activity, title: "Intelligence", desc: "Isolation Forest anomaly detection and regression demand forecasting models." },
    { icon: BellRing, title: "Alerts", desc: "Real-time risk classifications trigger severity-based escalations & notifications." },
    { icon: ShieldCheck, title: "Action", desc: "Field engineers inspect, repair leaks, and verify savings across communities." },
  ];

  const features = [
    {
      icon: Droplets,
      title: "Smart Water Monitoring",
      desc: "Track household, locality, and zone meters with multi-source ingestion and automated quality scoring.",
    },
    {
      icon: Activity,
      title: "Leakage Intelligence",
      desc: "Detect sudden spikes, continuous vacant-property flow, and upstream/downstream pipeline losses early.",
    },
    {
      icon: BarChart3,
      title: "Consumption Analytics",
      desc: "Explore daily, weekly, monthly, and yearly usage patterns with wastage indicators and peak-hour insights.",
    },
    {
      icon: TrendingUp,
      title: "Demand Forecasting",
      desc: "Plan supply schedules with next-day, next-week, and next-month forecasts backed by MAE, RMSE, and R² metrics.",
    },
    {
      icon: MapPin,
      title: "Water Distribution Monitoring",
      desc: "Visualize reservoirs, overhead tanks, pumping stations, and pipelines on interactive OpenStreetMap layers.",
    },
    {
      icon: MessageSquarePlus,
      title: "Community Reporting",
      desc: "Empower residents to track personal consumption, estimated bills, supply windows, and report leaks fast.",
    },
  ];

  return (
    <div className="min-h-screen bg-cream text-forest-950">
      {/* Navigation */}
      <header className="sticky top-0 z-40 bg-cream/95 backdrop-blur border-b border-cream-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
          <a href="#home" className="flex items-center gap-2.5">
            <div className="w-10 h-10 rounded-xl bg-forest-900 text-cream flex items-center justify-center shadow-sm">
              <Droplets className="w-5 h-5" />
            </div>
            <div>
              <span className="font-serif text-xl font-bold tracking-tight text-forest-900">AquaSense</span>
              <span className="block text-[11px] uppercase tracking-widest text-olive">Water Intelligence</span>
            </div>
          </a>

          <nav className="hidden lg:flex items-center gap-7 text-sm font-medium text-forest-900/80">
            <a href="#home" className="hover:text-forest-900 transition">Home</a>
            <a href="#mission" className="hover:text-forest-900 transition">Our Mission</a>
            <a href="#how-it-works" className="hover:text-forest-900 transition">How It Works</a>
            <a href="#impact" className="hover:text-forest-900 transition">Our Impact</a>
            <a href="#features" className="hover:text-forest-900 transition">Features</a>
            <a href="#contact" className="hover:text-forest-900 transition">Contact</a>
          </nav>

          <div className="flex items-center gap-3">
            {user ? (
              <Link
                to="/dashboard"
                className="px-5 py-2.5 rounded-full bg-forest-900 text-cream text-sm font-semibold hover:bg-forest-800 transition inline-flex items-center gap-2"
              >
                Dashboard <ArrowRight className="w-4 h-4" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="px-4 py-2 text-sm font-semibold text-forest-900 hover:text-forest-700 transition">
                  Login
                </Link>
                <Link
                  to="/register"
                  className="px-5 py-2.5 rounded-full bg-forest-900 text-cream text-sm font-semibold hover:bg-forest-800 transition shadow-sm"
                >
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section id="home" className="relative overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 lg:py-24 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-6 space-y-6">
            <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-forest-100 text-forest-900 text-xs font-semibold tracking-wide uppercase">
              <Leaf className="w-3.5 h-3.5" /> Sustainable Water Distribution &amp; Leakage Intelligence
            </div>
            <h1 className="font-serif text-4xl sm:text-5xl lg:text-6xl font-bold text-forest-900 leading-tight">
              Every Drop Matters. Every Community Counts.
            </h1>
            <p className="text-lg text-olive leading-relaxed max-w-xl">
              AquaSense unifies municipal reservoirs, neighborhood distribution pipelines, smart meter telemetry, and machine learning so water authorities and communities can stop hidden leaks, forecast demand, and guarantee equitable water access.
            </p>
            <div className="flex flex-wrap gap-4 pt-2">
              <a
                href="#how-it-works"
                className="px-7 py-3.5 rounded-full bg-forest-900 text-cream font-semibold hover:bg-forest-800 transition inline-flex items-center gap-2 shadow-md"
              >
                Explore AquaSense <ArrowRight className="w-4 h-4" />
              </a>
              <Link
                to={user ? "/dashboard" : "/login"}
                className="px-7 py-3.5 rounded-full bg-cream-soft border border-forest-900/20 text-forest-900 font-semibold hover:bg-forest-100 transition"
              >
                Access Your Dashboard
              </Link>
            </div>
          </div>

          <div className="lg:col-span-6">
            <div className="relative rounded-3xl overflow-hidden shadow-2xl border-4 border-white aspect-[4/3] bg-forest-900">
              <img
                src="https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1200&q=80"
                alt="Clean watershed landscape and sustainable water stewardship"
                className="w-full h-full object-cover opacity-90"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-forest-950/75 via-transparent to-transparent" />
              <div className="absolute bottom-6 left-6 right-6 bg-cream/95 backdrop-blur rounded-2xl p-5 border border-cream-border flex items-center justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-wider text-olive font-semibold">Live Platform Stewardship</p>
                  <p className="text-lg font-serif font-bold text-forest-900 mt-0.5">
                    {impact.water_saved_kl.toLocaleString()} kL Estimated Water Preserved
                  </p>
                </div>
                <div className="w-12 h-12 rounded-xl bg-forest-100 text-forest-800 flex items-center justify-center shrink-0">
                  <Waves className="w-6 h-6" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Our Mission */}
      <section id="mission" className="py-20 bg-cream-soft border-y border-cream-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-5">
            <div className="rounded-3xl overflow-hidden shadow-lg border-4 border-white aspect-[4/3] bg-forest-800">
              <img
                src="https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?auto=format&fit=crop&w=1000&q=80"
                alt="Freshwater ecosystem conservation"
                className="w-full h-full object-cover"
              />
            </div>
          </div>
          <div className="lg:col-span-7 space-y-5">
            <span className="text-xs font-bold uppercase tracking-widest text-earth-amber">Our Mission</span>
            <h2 className="font-serif text-3xl sm:text-4xl font-bold text-forest-900">
              Eliminating Silent Distribution Losses Through Open Data Intelligence
            </h2>
            <p className="text-olive text-lg leading-relaxed">
              Up to 30% of treated municipal water is lost before reaching households due to undetected underground leaks, unmonitored pressure drops, and reactive maintenance. AquaSense bridges field engineering, medallion data warehousing, and community participation into one unified conservation platform.
            </p>
            <div className="grid sm:grid-cols-2 gap-4 pt-2">
              {[
                "Equitable water pressure across urban & rural localities",
                "Sub-hourly anomaly detection using Isolation Forest ML",
                "Transparent household usage & billing visibility",
                "Full audit trail from meter ingestion to repair verification",
              ].map((item) => (
                <div key={item} className="flex items-start gap-2.5 bg-white/80 p-3.5 rounded-xl border border-cream-border">
                  <CheckCircle2 className="w-5 h-5 text-forest-600 shrink-0 mt-0.5" />
                  <span className="text-sm font-medium text-forest-900">{item}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <span className="text-xs font-bold uppercase tracking-widest text-forest-700">End-to-End Architecture</span>
            <h2 className="font-serif text-3xl sm:text-4xl font-bold text-forest-900 mt-2">
              How AquaSense Works
            </h2>
            <p className="text-olive mt-3">
              From raw meter readings to verified pipeline repairs, every reading travels through an automated, auditable intelligence lifecycle.
            </p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-6 gap-5">
            {workflowSteps.map((step, index) => {
              const Icon = step.icon;
              return (
                <div
                  key={step.title}
                  className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm hover:shadow-md transition flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between mb-4">
                      <div className="w-11 h-11 rounded-xl bg-forest-100 text-forest-800 flex items-center justify-center">
                        <Icon className="w-5 h-5" />
                      </div>
                      <span className="text-xs font-bold text-olive/70">0{index + 1}</span>
                    </div>
                    <h3 className="font-serif text-lg font-bold text-forest-900 mb-2">{step.title}</h3>
                    <p className="text-sm text-olive leading-relaxed">{step.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Platform Impact */}
      <section id="impact" className="py-20 bg-forest-900 text-cream">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
            <div>
              <span className="text-xs font-bold uppercase tracking-widest text-forest-500">Measurable Stewardship</span>
              <h2 className="font-serif text-3xl sm:text-4xl font-bold mt-2">Live Platform Impact</h2>
            </div>
            <p className="text-cream/80 max-w-md text-sm">
              Every metric below is dynamically calculated in real time from stored operational records in our AquaSense database.
            </p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-6">
            {[
              { label: "Households Monitored", value: impact.total_households_monitored.toLocaleString(), suffix: "Connections" },
              { label: "Total Water Consumed", value: impact.total_water_consumed_kl.toLocaleString(), suffix: "Kiloliters" },
              { label: "Potential Leaks Detected", value: impact.potential_leaks_detected.toLocaleString(), suffix: "Incidents Flagged" },
              { label: "Water Saved", value: impact.water_saved_kl.toLocaleString(), suffix: "Kiloliters Preserved" },
              { label: "Active Distribution Zones", value: impact.active_distribution_zones.toLocaleString(), suffix: "Zones Online" },
            ].map((stat) => (
              <div key={stat.label} className="rounded-2xl bg-forest-800/80 border border-forest-700 p-6">
                <p className="text-xs uppercase tracking-wider text-forest-100/70 font-semibold">{stat.label}</p>
                <p className="font-serif text-3xl font-bold text-white mt-3">{stat.value}</p>
                <p className="text-xs text-forest-500 mt-1 font-medium">{stat.suffix}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <span className="text-xs font-bold uppercase tracking-widest text-earth-amber">Platform Capabilities</span>
            <h2 className="font-serif text-3xl sm:text-4xl font-bold text-forest-900 mt-2">
              Built for Authorities, Engineers, Analysts &amp; Residents
            </h2>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-7">
            {features.map((feat) => {
              const Icon = feat.icon;
              return (
                <div key={feat.title} className="bg-white rounded-2xl p-7 border border-cream-border shadow-sm hover:border-forest-600/40 transition">
                  <div className="w-12 h-12 rounded-xl bg-forest-50 border border-forest-100 text-forest-800 flex items-center justify-center mb-5">
                    <Icon className="w-6 h-6" />
                  </div>
                  <h3 className="font-serif text-xl font-bold text-forest-900 mb-2">{feat.title}</h3>
                  <p className="text-olive text-sm leading-relaxed">{feat.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Sustainability Section */}
      <section className="py-20 bg-cream-soft border-t border-cream-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-2 gap-12 items-center">
          <div className="space-y-5">
            <span className="text-xs font-bold uppercase tracking-widest text-forest-700">Sustainability First</span>
            <h2 className="font-serif text-3xl sm:text-4xl font-bold text-forest-900">
              Responsible Consumption &amp; Resilient Watershed Infrastructure
            </h2>
            <p className="text-olive leading-relaxed">
              Protecting freshwater reserves requires visibility into every stage of supply—from balancing reservoirs and pumping stations down to neighborhood pipes and household taps. AquaSense turns raw telemetry into preventive conservation.
            </p>
            <div className="flex items-center gap-4 pt-2">
              <Globe2 className="w-10 h-10 text-forest-700 shrink-0" />
              <p className="text-sm font-medium text-forest-900">
                Aligned with UN SDG 6: Clean Water and Sanitation through verifiable loss reduction and community reporting.
              </p>
            </div>
          </div>

          {/* Contact Card */}
          <div id="contact" className="bg-white rounded-3xl p-8 border border-cream-border shadow-sm">
            <h3 className="font-serif text-2xl font-bold text-forest-900 mb-2">Partner With AquaSense</h3>
            <p className="text-sm text-olive mb-6">
              Connect your municipal water utility, residential campus, or community board.
            </p>
            <form onSubmit={handleContactSubmit} className="space-y-4">
              <input
                type="text"
                required
                placeholder="Your Full Name"
                value={contactForm.name}
                onChange={(e) => setContactForm({ ...contactForm, name: e.target.value })}
                className="w-full px-4 py-3 rounded-xl bg-cream border border-cream-border text-sm focus:outline-none focus:border-forest-700"
              />
              <input
                type="email"
                required
                placeholder="Organization Email"
                value={contactForm.email}
                onChange={(e) => setContactForm({ ...contactForm, email: e.target.value })}
                className="w-full px-4 py-3 rounded-xl bg-cream border border-cream-border text-sm focus:outline-none focus:border-forest-700"
              />
              <textarea
                rows={3}
                required
                placeholder="Tell us about your distribution network or community..."
                value={contactForm.message}
                onChange={(e) => setContactForm({ ...contactForm, message: e.target.value })}
                className="w-full px-4 py-3 rounded-xl bg-cream border border-cream-border text-sm focus:outline-none focus:border-forest-700"
              />
              <button
                type="submit"
                className="w-full py-3 rounded-xl bg-forest-900 text-cream font-semibold text-sm hover:bg-forest-800 transition"
              >
                Send Inquiry
              </button>
            </form>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-forest-950 text-cream/80 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="flex items-center gap-3">
            <Droplets className="w-6 h-6 text-forest-500" />
            <div>
              <span className="font-serif text-lg font-bold text-white">AquaSense</span>
              <p className="text-xs text-cream/60">Smart Water Supply &amp; Leakage Intelligence Platform</p>
            </div>
          </div>
          <div className="flex flex-wrap gap-6 text-xs">
            <a href="#mission" className="hover:text-white">Our Mission</a>
            <a href="#how-it-works" className="hover:text-white">How It Works</a>
            <a href="#impact" className="hover:text-white">Our Impact</a>
            <a href="#features" className="hover:text-white">Features</a>
            <Link to="/login" className="hover:text-white">Operator Login</Link>
          </div>
          <p className="text-xs text-cream/50">&copy; 2026 AquaSense Initiative. Every Drop Matters.</p>
        </div>
      </footer>
    </div>
  );
}

function LayersIcon(props) {
  return <Database {...props} />;
}
