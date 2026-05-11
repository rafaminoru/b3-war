"use client";

import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine, Legend,
} from "recharts";
import { DATE_LABELS } from "@/lib/data";
import { fmtBRL, fmtDate } from "@/lib/utils";
import type { StockRow, WarEvent } from "@/types";

interface PriceChartProps {
  stocks: StockRow[];
  warEvents?: WarEvent[];
  showMultiple?: boolean;
}

const COLORS = [
  "#6366f1", "#f59e0b", "#10b981", "#ef4444",
  "#8b5cf6", "#06b6d4", "#f97316", "#84cc16",
];

export function PriceChart({ stocks, warEvents = [], showMultiple = false }: PriceChartProps) {
  const displayStocks = showMultiple ? stocks.slice(0, 5) : stocks.slice(0, 1);

  // Normaliza: índice base 100 pelo primeiro ponto
  const allDates = Array.from(
    new Set(displayStocks.flatMap((s) => s.records.map((r) => r.date)))
  ).sort();

  const chartData = allDates.map((date) => {
    const point: Record<string, string | number> = { date };
    displayStocks.forEach((stock) => {
      const base = stock.records[0]?.close ?? 1;
      const rec = stock.records.find((r) => r.date === date);
      if (rec) point[stock.ticker] = parseFloat(((rec.close / base) * 100).toFixed(2));
    });
    return point;
  });

  const warOnChart = warEvents.filter((e) =>
    allDates.some((d) => d >= e.date.slice(0, 10))
  );

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <p className="text-xs text-gray-400 mb-3">Base 100 = primeiro pregão registrado</p>
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={chartData} margin={{ top: 8, right: 16, bottom: 8, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis
            dataKey="date"
            tickFormatter={(d) => DATE_LABELS[d] ?? fmtDate(d)}
            tick={{ fontSize: 11 }}
          />
          <YAxis
            tickFormatter={(v) => `${v}`}
            tick={{ fontSize: 11 }}
            domain={["auto", "auto"]}
          />
          <Tooltip
            formatter={(val, name) => [`${Number(val).toFixed(1)} (base 100)`, String(name)]}
            labelFormatter={(d) => DATE_LABELS[d] ?? fmtDate(d)}
          />
          {displayStocks.length > 1 && <Legend />}
          {displayStocks.map((s, i) => (
            <Line
              key={s.ticker}
              type="monotone"
              dataKey={s.ticker}
              stroke={COLORS[i % COLORS.length]}
              strokeWidth={2}
              dot={{ r: 4 }}
              connectNulls
            />
          ))}
          {warOnChart.map((ev) => {
            const nearestDate = allDates.find((d) => d >= ev.date.slice(0, 10));
            if (!nearestDate) return null;
            return (
              <ReferenceLine
                key={ev.date}
                x={nearestDate}
                stroke={ev.severity === "critical" ? "#dc2626" : "#f97316"}
                strokeDasharray="4 2"
                label={{ value: "⚡", position: "top", fontSize: 12 }}
              />
            );
          })}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
