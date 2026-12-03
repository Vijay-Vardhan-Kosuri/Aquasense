import React from "react";
export default function ComplaintTimeline({ history = [] }) {
  return <ul className="space-y-1 text-xs text-olive">{history.map((h, i) => <li key={i}>{h.status} — {h.by || "System"}</li>)}</ul>;
}
