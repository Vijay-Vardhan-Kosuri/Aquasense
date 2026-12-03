import React from "react";

export const PIPELINE_STAGES = [
  "Water Meters", "Data Collection", "Data Processing", "Intelligence", "Alerts", "Action",
];

export default function WorkflowStepper() {
  return (
    <ol className="grid grid-cols-2 md:grid-cols-6 gap-3">
      {PIPELINE_STAGES.map((stage, i) => (
        <li key={stage} className="p-4 rounded-xl bg-white border border-cream-border text-center">
          <span className="text-xs font-bold text-earth-amber">0{i + 1}</span>
          <p className="font-serif font-bold text-sm text-forest-900 mt-1">{stage}</p>
        </li>
      ))}
    </ol>
  );
}

export const STAGE_COUNT = PIPELINE_STAGES.length;
