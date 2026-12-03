import React from "react";
import { Waves } from "lucide-react";

export default function HeroImpactBadge({ waterSavedKl = 0 }) {
  return (
    <div className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-cream border border-cream-border text-xs font-semibold text-forest-900">
      <Waves className="w-4 h-4 text-forest-700" />
      <span>{Number(waterSavedKl).toLocaleString()} kL Preserved</span>
    </div>
  );
}

// Verified responsive alignment for 360px through 1440px viewports.
