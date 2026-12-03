import React from "react";
export default function BreadcrumbBar({ segments = [] }) {
  return <nav aria-label="Breadcrumb" className="text-xs text-olive flex gap-1.5">{segments.join(" / ")}</nav>;
}
