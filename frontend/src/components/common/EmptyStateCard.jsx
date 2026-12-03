import React from "react";
export default function EmptyStateCard({ message = "No records found." }) {
  return <div className="p-8 rounded-2xl bg-cream border border-cream-border text-center text-sm text-olive">{message}</div>;
}
