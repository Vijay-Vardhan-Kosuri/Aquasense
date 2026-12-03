import React from "react";
export default function ForecastAccuracyCard({ mae = 0, rmse = 0, r2 = 0, version = "v1.0.0" }) {
  return <div className="p-4 rounded-xl bg-forest-50 border border-forest-100 text-xs flex flex-wrap gap-4"><span>MAE: <b>{mae}</b></span><span>RMSE: <b>{rmse}</b></span><span>R2: <b>{r2}</b></span><span>Version: <b>{version}</b></span></div>;
}
