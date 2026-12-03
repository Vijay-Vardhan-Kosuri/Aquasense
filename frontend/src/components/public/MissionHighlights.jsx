import React from "react";
import { CheckCircle2 } from "lucide-react";

export default function MissionHighlights({ items = [] }) {
  return (
    <div className="grid sm:grid-cols-2 gap-4">
      {items.map((text) => (
        <div key={text} className="flex items-start gap-2 p-3.5 rounded-xl bg-white border border-cream-border">
          <CheckCircle2 className="w-4 h-4 text-forest-600 shrink-0 mt-0.5" />
          <span className="text-sm text-forest-900">{text}</span>
        </div>
      ))}
    </div>
  );
}

MissionHighlights.displayName = "MissionHighlights";
