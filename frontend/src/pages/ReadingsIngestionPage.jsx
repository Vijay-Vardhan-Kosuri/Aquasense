import React, { useEffect, useState } from "react";
import { Cpu, Download, FileUp, PlusCircle } from "lucide-react";
import api, { downloadAuthorizedFile } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export default function ReadingsIngestionPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const [meters, setMeters] = useState([]);
  const [readings, setReadings] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [manualForm, setManualForm] = useState({
    meter_serial: "",
    previous_reading: "",
    current_reading: "",
    unit: "L",
  });
  const [file, setFile] = useState(null);
  const [injectAnomaly, setInjectAnomaly] = useState(true);

  const loadData = () => {
    api.get("/meters/").then((r) => {
      const list = r.data.results || r.data || [];
      setMeters(list);
      if (list.length > 0 && !manualForm.meter_serial) {
        setManualForm((prev) => ({
          ...prev,
          meter_serial: list[0].meter_serial,
          previous_reading: String(list[0].last_reading_value),
        }));
      }
    });
    api.get("/meter-readings/").then((r) => setReadings(r.data.results || r.data || []));
    api.get("/ingestion-jobs/").then((r) => setJobs(r.data.results || r.data || [])).catch(() => {});
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post("/readings/ingest/", {
        source_format: "manual",
        readings: [
          {
            meter_serial: manualForm.meter_serial,
            reading_timestamp: new Date().toISOString(),
            previous_reading: Number(manualForm.previous_reading),
            current_reading: Number(manualForm.current_reading),
            unit: manualForm.unit,
          },
        ],
      });
      showToast(`Ingested ${res.data.accepted_records} reading(s) (Job ${res.data.job_code})`);
      loadData();
    } catch (err) {
      showToast(err.response?.data?.detail || "Ingestion failed", "error");
    }
  };

  const handleFileUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    try {
      const res = await api.post("/readings/upload/", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      showToast(`File processed: ${res.data.accepted_records} accepted, ${res.data.duplicate_records} duplicates, ${res.data.rejected_records} rejected.`);
      setFile(null);
      loadData();
    } catch (err) {
      showToast(err.response?.data?.detail || "File upload failed", "error");
    }
  };

  const handleSimulateIoT = async () => {
    try {
      const res = await api.post("/readings/simulate-iot/", { count: 10, inject_anomaly: injectAnomaly });
      showToast(`Simulated IoT batch complete: ${res.data.job.accepted_records} demo readings ingested.`);
      loadData();
    } catch (err) {
      showToast(err.response?.data?.detail || "Simulation failed", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-serif text-2xl font-bold text-forest-900">Water Meter Data Collection &amp; Ingestion</h1>
          <p className="text-sm text-olive">Manual entry, CSV/Excel batch imports, REST ingestion, and simulated IoT demo streams.</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => downloadAuthorizedFile("/readings/template/?format=csv", "aquasense_readings_template.csv")}
            className="px-3.5 py-2 rounded-xl bg-white border border-cream-border text-xs font-semibold text-forest-900 hover:bg-cream inline-flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5" /> CSV Template
          </button>
          <button
            onClick={() => downloadAuthorizedFile("/readings/template/?format=xlsx", "aquasense_readings_template.xlsx")}
            className="px-3.5 py-2 rounded-xl bg-white border border-cream-border text-xs font-semibold text-forest-900 hover:bg-cream inline-flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5" /> Excel Template
          </button>
        </div>
      </div>

      {hasPermission("readings.ingest") && (
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Manual Reading */}
          <form onSubmit={handleManualSubmit} className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm space-y-3">
            <h2 className="font-serif text-base font-bold text-forest-900 flex items-center gap-2">
              <PlusCircle className="w-4 h-4 text-forest-700" /> Manual Meter Reading
            </h2>
            <select
              value={manualForm.meter_serial}
              onChange={(e) => {
                const m = meters.find((x) => x.meter_serial === e.target.value);
                setManualForm({
                  ...manualForm,
                  meter_serial: e.target.value,
                  previous_reading: m ? String(m.last_reading_value) : "",
                });
              }}
              className="w-full px-3 py-2 rounded-xl bg-cream border border-cream-border text-xs"
            >
              {meters.map((m) => (
                <option key={m.id} value={m.meter_serial}>{m.meter_serial} ({m.household_account})</option>
              ))}
            </select>
            <div className="grid grid-cols-2 gap-2">
              <input
                type="number"
                step="0.01"
                required
                placeholder="Previous (L)"
                value={manualForm.previous_reading}
                onChange={(e) => setManualForm({ ...manualForm, previous_reading: e.target.value })}
                className="px-3 py-2 rounded-xl bg-cream border border-cream-border text-xs"
              />
              <input
                type="number"
                step="0.01"
                required
                placeholder="Current (L)"
                value={manualForm.current_reading}
                onChange={(e) => setManualForm({ ...manualForm, current_reading: e.target.value })}
                className="px-3 py-2 rounded-xl bg-cream border border-cream-border text-xs"
              />
            </div>
            <button type="submit" className="w-full py-2.5 rounded-xl bg-forest-900 text-cream text-xs font-semibold hover:bg-forest-800">
              Submit Validated Reading
            </button>
          </form>

          {/* CSV / Excel Upload */}
          <form onSubmit={handleFileUpload} className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm space-y-3">
            <h2 className="font-serif text-base font-bold text-forest-900 flex items-center gap-2">
              <FileUp className="w-4 h-4 text-forest-700" /> Batch CSV / Excel Upload
            </h2>
            <p className="text-xs text-olive">Idempotent deduplication blocks duplicate rows automatically.</p>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={(e) => setFile(e.target.files[0])}
              className="w-full text-xs text-olive file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:bg-forest-100 file:text-forest-900 file:font-semibold"
            />
            <button type="submit" disabled={!file} className="w-full py-2.5 rounded-xl bg-forest-700 text-white text-xs font-semibold hover:bg-forest-800 disabled:opacity-50">
              Upload &amp; Ingest Batch
            </button>
          </form>

          {/* Simulated IoT Demo Stream */}
          <div className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm space-y-3">
            <h2 className="font-serif text-base font-bold text-forest-900 flex items-center gap-2">
              <Cpu className="w-4 h-4 text-earth-amber" /> Simulated IoT Stream (Demo)
            </h2>
            <p className="text-xs text-olive">
              Generates synthetic smart-meter telemetry clearly tagged as simulated data (not physical hardware).
            </p>
            <label className="flex items-center gap-2 text-xs text-forest-900">
              <input type="checkbox" checked={injectAnomaly} onChange={(e) => setInjectAnomaly(e.target.checked)} />
              Inject high-flow leak anomaly sample
            </label>
            <button onClick={handleSimulateIoT} className="w-full py-2.5 rounded-xl bg-earth-amber text-white text-xs font-semibold hover:opacity-90">
              Generate 10 Simulated Readings
            </button>
          </div>
        </div>
      )}

      {/* Ingestion Jobs & Recent Readings */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm overflow-x-auto">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-3">Recent Meter Readings</h2>
          <table className="w-full text-xs text-left">
            <thead className="uppercase text-olive border-b border-cream-border">
              <tr>
                <th className="py-2">Meter</th>
                <th className="py-2">Zone</th>
                <th className="py-2">Consumed (L)</th>
                <th className="py-2">Source</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-border">
              {readings.slice(0, 12).map((r) => (
                <tr key={r.id}>
                  <td className="py-2.5 font-semibold text-forest-900">{r.meter_serial}</td>
                  <td className="py-2.5">{r.zone_name}</td>
                  <td className="py-2.5 font-medium">{r.consumption_liters}</td>
                  <td className="py-2.5"><span className="px-2 py-0.5 rounded bg-cream-soft">{r.data_source}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="bg-white rounded-2xl p-5 border border-cream-border shadow-sm overflow-x-auto">
          <h2 className="font-serif text-lg font-bold text-forest-900 mb-3">Ingestion Jobs</h2>
          <table className="w-full text-xs text-left">
            <thead className="uppercase text-olive border-b border-cream-border">
              <tr>
                <th className="py-2">Job Code</th>
                <th className="py-2">Format</th>
                <th className="py-2">Accepted / Dup / Rej</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-border">
              {jobs.slice(0, 12).map((j) => (
                <tr key={j.id}>
                  <td className="py-2.5 font-semibold text-forest-900">{j.job_code}</td>
                  <td className="py-2.5">{j.source_format}</td>
                  <td className="py-2.5">{j.accepted_records} / {j.duplicate_records} / {j.rejected_records}</td>
                  <td className="py-2.5"><span className="px-2 py-0.5 rounded bg-forest-50 text-forest-800 font-semibold">{j.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
