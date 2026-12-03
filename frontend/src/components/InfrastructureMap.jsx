import React, { useEffect, useRef } from "react";
import L from "leaflet";

export default function InfrastructureMap({ mapData }) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current) return;

    if (!mapRef.current) {
      mapRef.current = L.map(containerRef.current).setView([17.425, 78.42], 12);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(mapRef.current);
    }

    const map = mapRef.current;
    // Clear existing non-tile layers
    map.eachLayer((layer) => {
      if (!(layer instanceof L.TileLayer)) {
        map.removeLayer(layer);
      }
    });

    if (!mapData) return;

    const bounds = [];

    (mapData.reservoirs || []).forEach((r) => {
      const lat = Number(r.latitude);
      const lng = Number(r.longitude);
      if (isNaN(lat) || isNaN(lng)) return;
      bounds.push([lat, lng]);
      L.circleMarker([lat, lng], { radius: 10, color: "#1B4332", fillColor: "#2D6A4F", fillOpacity: 0.85 })
        .addTo(map)
        .bindPopup(`<b>Reservoir: ${r.name}</b><br/>Fill: ${r.fill_percentage}%<br/>Status: ${r.status}`);
    });

    (mapData.storage_tanks || []).forEach((t) => {
      const lat = Number(t.latitude);
      const lng = Number(t.longitude);
      if (isNaN(lat) || isNaN(lng)) return;
      bounds.push([lat, lng]);
      L.circleMarker([lat, lng], { radius: 7, color: "#40916C", fillColor: "#52B788", fillOpacity: 0.85 })
        .addTo(map)
        .bindPopup(`<b>Tank: ${t.name}</b> (${t.tank_type})<br/>Fill: ${t.fill_percentage}%`);
    });

    (mapData.pumping_stations || []).forEach((p) => {
      const lat = Number(p.latitude);
      const lng = Number(p.longitude);
      if (isNaN(lat) || isNaN(lng)) return;
      bounds.push([lat, lng]);
      L.circleMarker([lat, lng], { radius: 7, color: "#6B705C", fillColor: "#B5651D", fillOpacity: 0.85 })
        .addTo(map)
        .bindPopup(`<b>Pump Station: ${p.name}</b><br/>Flow: ${p.active_flow_lpm} L/min<br/>Pressure: ${p.discharge_pressure_bar} bar`);
    });

    (mapData.pipelines || []).forEach((pipe) => {
      const sLat = Number(pipe.start_lat);
      const sLng = Number(pipe.start_lng);
      const eLat = Number(pipe.end_lat);
      const eLng = Number(pipe.end_lng);
      if ([sLat, sLng, eLat, eLng].some(isNaN)) return;
      const color =
        pipe.status === "confirmed_leak"
          ? "#B91C1C"
          : pipe.status === "suspected_leak"
          ? "#D97706"
          : "#2D6A4F";
      L.polyline(
        [
          [sLat, sLng],
          [eLat, eLng],
        ],
        { color, weight: 4, opacity: 0.85 }
      )
        .addTo(map)
        .bindPopup(`<b>Pipeline: ${pipe.code}</b><br/>${pipe.name}<br/>Status: ${pipe.status}<br/>Delta: ${pipe.flow_delta_lpm} L/min`);
    });

    (mapData.active_incidents || []).forEach((inc) => {
      const lat = Number(inc.latitude);
      const lng = Number(inc.longitude);
      if (isNaN(lat) || isNaN(lng)) return;
      bounds.push([lat, lng]);
      L.circleMarker([lat, lng], { radius: 8, color: "#991B1B", fillColor: "#EF4444", fillOpacity: 0.9 })
        .addTo(map)
        .bindPopup(`<b>Leak Alert: ${inc.incident_code}</b><br/>Risk: ${inc.risk_classification}<br/>Observed: ${inc.observed_consumption_liters}L`);
    });

    if (bounds.length > 0) {
      map.fitBounds(bounds, { padding: [30, 30], maxZoom: 13 });
    }
  }, [mapData]);

  return <div ref={containerRef} className="w-full h-[420px] rounded-2xl border border-cream-border shadow-inner bg-cream-soft" />;
}
