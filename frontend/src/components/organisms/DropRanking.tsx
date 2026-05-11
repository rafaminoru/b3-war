"use client";

import { useState } from "react";
import Link from "next/link";
import { TrendingDown } from "lucide-react";
import { Badge } from "@/components/atoms/Badge";
import { Chip } from "@/components/atoms/Chip";
import { fmtDate } from "@/lib/utils";
import { DATE_LABELS } from "@/lib/data";
import { H3 } from "@/components/atoms/Typography";
import type { StockRow, B3Data } from "@/types";

interface DropRankingProps {
  rows: StockRow[];
  dates: B3Data["dates"];
  topN?: number;
}

export function DropRanking({ rows, dates, topN = 10 }: DropRankingProps) {
  const [mode, setMode] = useState<"date" | "period">("period");
  const [selectedDate, setSelectedDate] = useState(dates[dates.length - 1]);

  const ranked = [...rows]
    .map((r) => {
      if (mode === "period") return { ticker: r.ticker, sector: r.sector, pct: r.max_drop };
      const rec = r.records.find((x) => x.date === selectedDate);
      return { ticker: r.ticker, sector: r.sector, pct: rec?.change_pct ?? null };
    })
    .filter((r): r is typeof r & { pct: number } => r.pct !== null)
    .sort((a, b) => a.pct - b.pct)
    .slice(0, topN);

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <div className="flex items-center justify-between mb-4">
        <H3 className="flex items-center gap-2">
          <TrendingDown className="w-4 h-4 text-red-500" />
          Top {topN} Maiores Quedas
        </H3>
        <div className="flex gap-1.5">
          <Chip label="No período" active={mode === "period"} onClick={() => setMode("period")} />
          <Chip label="Por data" active={mode === "date"} onClick={() => setMode("date")} />
        </div>
      </div>

      {mode === "date" && (
        <div className="flex flex-wrap gap-1.5 mb-3">
          {dates.map((d) => (
            <Chip
              key={d}
              label={DATE_LABELS[d] ?? fmtDate(d)}
              active={selectedDate === d}
              onClick={() => setSelectedDate(d)}
            />
          ))}
        </div>
      )}

      <ol className="space-y-2">
        {ranked.map((item, i) => (
          <li key={item.ticker} className="flex items-center gap-3">
            <span className="w-6 text-xs text-gray-400 text-right shrink-0">{i + 1}.</span>
            <Link href={`/stocks/${item.ticker}`} className="font-bold text-indigo-700 hover:underline w-16 shrink-0">
              {item.ticker}
            </Link>
            <div className="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
              <div
                className="bg-red-500 h-full rounded-full"
                style={{ width: `${Math.min(Math.abs(item.pct) * 10, 100)}%` }}
              />
            </div>
            <Badge value={item.pct} size="sm" />
          </li>
        ))}
      </ol>
    </div>
  );
}
