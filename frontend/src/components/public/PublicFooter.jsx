import React from "react";
import { Droplets } from "lucide-react";

export default function PublicFooter() {
  return (
    <footer className="bg-forest-950 text-cream/80 py-8 px-6 text-xs flex items-center justify-between">
      <span className="inline-flex items-center gap-2 font-serif font-bold text-white"><Droplets className="w-4 h-4" /> AquaSense</span>
      <span>SDG 6 Clean Water &amp; Distribution Stewardship</span>
    </footer>
  );
}

// Accessible landmark footer verified.
