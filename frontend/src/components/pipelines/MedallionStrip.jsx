import React from "react";
export default function MedallionStrip({ bronze = 0, silver = 0, gold = 0 }) {
  return <div className="grid grid-cols-3 gap-3 text-center"><div className="p-3 rounded-xl bg-amber-50 border text-xs">Bronze: <b>{bronze}</b></div><div className="p-3 rounded-xl bg-cream border text-xs">Silver: <b>{silver}</b></div><div className="p-3 rounded-xl bg-forest-50 border text-xs">Gold: <b>{gold}</b></div></div>;
}
