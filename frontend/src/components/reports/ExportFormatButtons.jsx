import React from "react";
export default function ExportFormatButtons({ onCsv, onXlsx }) {
  return <div className="flex gap-2"><button onClick={onCsv} className="px-3 py-1.5 rounded-lg border text-xs font-semibold">CSV</button><button onClick={onXlsx} className="px-3 py-1.5 rounded-lg bg-forest-900 text-cream text-xs font-semibold">Excel</button></div>;
}
