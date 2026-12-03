import React from "react";
export default function PaginationBar({ page = 1, hasNext, onPrev, onNext }) {
  return <div className="flex items-center justify-between pt-3 text-xs text-olive"><button disabled={page <= 1} onClick={onPrev} className="px-3 py-1 rounded border disabled:opacity-40">Previous</button><span>Page {page}</span><button disabled={!hasNext} onClick={onNext} className="px-3 py-1 rounded border disabled:opacity-40">Next</button></div>;
}
