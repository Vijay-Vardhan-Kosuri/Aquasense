import React from "react";
export default function RoleBadge({ role }) {
  return <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-forest-100 text-forest-800">{String(role || "").replaceAll("_", " ")}</span>;
}
