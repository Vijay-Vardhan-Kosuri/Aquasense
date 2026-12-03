import React, { useEffect, useState } from "react";
import { Droplet, Factory, GitCommitHorizontal, MapPin } from "lucide-react";
import api from "../api/client";
import InfrastructureMap from "../components/InfrastructureMap";

export default function InfrastructurePage() {
  const [mapData, setMapData] = useState(null);
  const [efficiency, setEfficiency] = useState([]);
  const [localities, setLocalities] = useState([]);
  const [tab, setTab] = useState("map");

  useEffect(() => {
    api.get("/infrastructure/map/").then((r) => setMapData(r.data)).catch(() => {});
    api.get("/analytics/distribution-efficiency/").then((r) => setEfficiency(r.data.zones || [])).catch(() => {});
    api.get("/localities/").then((r) => setLocalities(r.data.results || r.data || [])).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-serif text-2xl font-bold text-forest-900">Water Infrastructure &amp; Distribution Network</h1>
          <p className="text-sm text-olive">Geospatial network assets, reservoir storage levels, pipeline flow deltas &amp; supply schedules.</p>
        </div>
        <div className="flex gap-2 bg-white p-1 rounded-xl border border-cream-border">
          {[
            { id: "map", label: "Interactive Map" },
            { id: "assets", label: "Assets & Storage" },
            { id: "efficiency", label: "Zone Efficiency" },
            { id: "schedules", label: "Supply Schedules" },
          ].map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold transition ${
                tab === t.id ? "bg-forest-900 text-cream" : "text-forest-900 hover:bg-cream"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {tab === "map" && (
        <div className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm space-y-3">
          <div className="flex flex-wrap gap-4 text-xs text-olive">
            <span className="inline-flex items-center gap-1.5"><span className="w-3 h-3 rounded-full bg-forest-700 inline-block" /> Reservoirs &amp; Tanks</span>
            <span className="inline-flex items-center gap-1.5"><span className="w-3 h-3 rounded-full bg-earth-amber inline-block" /> Pumping Stations</span>
            <span className="inline-flex items-center gap-1.5"><span className="w-3 h-3 rounded-full bg-red-600 inline-block" /> Suspected / Active Leak</span>
          </div>
          <InfrastructureMap mapData={mapData} />
        </div>
      )}

      {tab === "assets" && (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm">
            <h2 className="font-serif text-lg font-bold text-forest-900 mb-4 flex items-center gap-2">
              <Droplet className="w-4 h-4 text-forest-700" /> Reservoirs &amp; Storage Tanks
            </h2>
            <div className="space-y-4">
              {[...(mapData?.reservoirs || []), ...(mapData?.storage_tanks || [])].map((item) => (
                <div key={item.code} className="p-4 rounded-xl bg-cream border border-cream-border">
                  <div className="flex justify-between text-sm font-semibold text-forest-900">
                    <span>{item.name}</span>
                    <span>{item.fill_percentage}%</span>
                  </div>
                  <div className="w-full h-2.5 bg-cream-border rounded-full mt-2 overflow-hidden">
                    <div
                      className={`h-full rounded-full ${item.fill_percentage < 40 ? "bg-earth-terracotta" : "bg-forest-600"}`}
                      style={{ width: `${Math.min(item.fill_percentage, 100)}%` }}
                    />
                  </div>
                  <p className="text-xs text-olive mt-1.5">
                    Code: {item.code} • Capacity: {Number(item.capacity_liters).toLocaleString()} L • Status: {item.status}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm">
            <h2 className="font-serif text-lg font-bold text-forest-900 mb-4 flex items-center gap-2">
              <GitCommitHorizontal className="w-4 h-4 text-forest-700" /> Pipelines &amp; Pumping Stations
            </h2>
            <div className="space-y-3">
              {(mapData?.pipelines || []).map((p) => (
                <div key={p.code} className="p-3.5 rounded-xl bg-cream border border-cream-border flex items-center justify-between gap-4">
                  <div>
                    <p className="text-sm font-semibold text-forest-900">{p.name} ({p.code})</p>
                    <p className="text-xs text-olive">
                      {p.material} • {p.diameter_mm}mm • Upstream {p.upstream_flow_lpm} LPM / Downstream {p.downstream_flow_lpm} LPM
                    </p>
                  </div>
                  <span
                    className={`px-2.5 py-1 rounded-full text-xs font-semibold ${
                      p.status === "active"
                        ? "bg-forest-100 text-forest-800"
                        : "bg-amber-100 text-earth-terracotta"
                    }`}
                  >
                    {p.status}
                  </span>
                </div>
              ))}
              {(mapData?.pumping_stations || []).map((ps) => (
                <div key={ps.code} className="p-3.5 rounded-xl bg-forest-50 border border-forest-100 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-semibold text-forest-900 flex items-center gap-1.5">
                      <Factory className="w-3.5 h-3.5" /> {ps.name}
                    </p>
                    <p className="text-xs text-olive">Active Flow: {ps.active_flow_lpm} / {ps.max_flow_lpm} LPM • {ps.discharge_pressure_bar} bar</p>
                  </div>
                  <span className="text-xs font-semibold text-forest-800">{ps.status}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === "efficiency" && (
        <div className="bg-white rounded-2xl p-6 border border-cream-border shadow-sm overflow-x-auto">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-4">Zone Water Supply vs. Billed Consumption Efficiency</h2>
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-olive border-b border-cream-border">
              <tr>
                <th className="py-3">Zone</th>
                <th className="py-3">Supplied (L)</th>
                <th className="py-3">Billed Consumed (L)</th>
                <th className="py-3">Distribution Loss (L)</th>
                <th className="py-3">Efficiency (%)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-border">
              {efficiency.map((z) => (
                <tr key={z.zone}>
                  <td className="py-3 font-semibold text-forest-900">{z.zone}</td>
                  <td className="py-3">{z.supplied_liters.toLocaleString()}</td>
                  <td className="py-3">{z.consumed_liters.toLocaleString()}</td>
                  <td className="py-3 text-earth-terracotta font-medium">{z.loss_liters.toLocaleString()}</td>
                  <td className="py-3">
                    <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${z.efficiency_pct >= 85 ? "bg-forest-100 text-forest-800" : "bg-amber-100 text-earth-terracotta"}`}>
                      {z.efficiency_pct}%
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "schedules" && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {localities.map((loc) => (
            <div key={loc.id} className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-serif font-bold text-forest-900 flex items-center gap-1.5">
                    <MapPin className="w-4 h-4 text-forest-600" /> {loc.name}
                  </h3>
                  <p className="text-xs text-olive">{loc.zone_name} • {loc.code}</p>
                </div>
                <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-forest-50 text-forest-800 border border-forest-100">
                  {loc.availability_status}
                </span>
              </div>
              <p className="text-sm font-medium text-forest-900 mt-4">{loc.supply_window_description}</p>
              <p className="text-xs text-olive mt-1">{loc.households_count} registered households</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
