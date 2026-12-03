import React from "react";
export default function SearchFilterBar({ query, onQueryChange, placeholder = "Search records..." }) {
  return <input type="search" value={query} onChange={(e) => onQueryChange(e.target.value)} placeholder={placeholder} className="px-3.5 py-2 rounded-xl bg-white border border-cream-border text-xs w-full sm:w-64" />;
}
