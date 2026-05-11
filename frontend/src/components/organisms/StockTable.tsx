"use client";

import { useState, useMemo } from "react";
import Link from "next/link";
import { ArrowUpDown, ArrowUp, ArrowDown } from "lucide-react";
import { Badge, SectorBadge } from "@/components/atoms/Badge";
import { Chip } from "@/components/atoms/Chip";
import { fmtBRL, fmtDate, colorForPct } from "@/lib/utils";
import { DATE_LABELS } from "@/lib/data";
import type { StockRow, B3Data } from "@/types";

type SortKey = "ticker" | "sector" | "open" | "high" | "low" | "close" | "change_pct" | "max_drop";

interface StockTableProps {
  rows: StockRow[];
  dates: B3Data["dates"];
}

export function StockTable({ rows, dates }: StockTableProps) {
  const [selectedDate, setSelectedDate] = useState(dates[dates.length - 1]);
  const [sortKey, setSortKey] = useState<SortKey>("change_pct");
  const [sortAsc, setSortAsc] = useState(true);
  const [search, setSearch] = useState("");

  const filtered = useMemo(() => {
    const q = search.toLowerCase();
    return rows.filter(
      (r) => r.ticker.toLowerCase().includes(q) || r.sector.toLowerCase().includes(q)
    );
  }, [rows, search]);

  const sorted = useMemo(() => {
    return [...filtered].sort((a, b) => {
      const ra = a.records.find((r) => r.date === selectedDate);
      const rb = b.records.find((r) => r.date === selectedDate);

      let av: number | string = 0;
      let bv: number | string = 0;

      if (sortKey === "ticker") { av = a.ticker; bv = b.ticker; }
      else if (sortKey === "sector") { av = a.sector; bv = b.sector; }
      else if (sortKey === "open") { av = ra?.open ?? -Infinity; bv = rb?.open ?? -Infinity; }
      else if (sortKey === "high") { av = ra?.high ?? -Infinity; bv = rb?.high ?? -Infinity; }
      else if (sortKey === "low") { av = ra?.low ?? -Infinity; bv = rb?.low ?? -Infinity; }
      else if (sortKey === "close") { av = ra?.close ?? -Infinity; bv = rb?.close ?? -Infinity; }
      else if (sortKey === "change_pct") { av = ra?.change_pct ?? -Infinity; bv = rb?.change_pct ?? -Infinity; }
      else if (sortKey === "max_drop") { av = a.max_drop ?? -Infinity; bv = b.max_drop ?? -Infinity; }

      if (av < bv) return sortAsc ? -1 : 1;
      if (av > bv) return sortAsc ? 1 : -1;
      return 0;
    });
  }, [filtered, sortKey, sortAsc, selectedDate]);

  function toggleSort(key: SortKey) {
    if (sortKey === key) setSortAsc(!sortAsc);
    else { setSortKey(key); setSortAsc(true); }
  }

  function SortIcon({ k }: { k: SortKey }) {
    if (sortKey !== k) return <ArrowUpDown className="w-3 h-3 opacity-40" />;
    return sortAsc ? <ArrowUp className="w-3 h-3" /> : <ArrowDown className="w-3 h-3" />;
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2">
        <input
          type="text"
          placeholder="Buscar ticker ou setor..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="border border-gray-300 rounded-lg px-3 py-1.5 text-sm flex-1 min-w-48 focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
        <div className="flex flex-wrap gap-1.5">
          {dates.map((d) => (
            <Chip
              key={d}
              label={DATE_LABELS[d] ?? fmtDate(d)}
              active={selectedDate === d}
              onClick={() => setSelectedDate(d)}
            />
          ))}
        </div>
      </div>

      <div className="overflow-x-auto rounded-xl border border-gray-200">
        <table className="min-w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              {[
                { k: "ticker" as SortKey, label: "Ticker" },
                { k: "sector" as SortKey, label: "Setor" },
                { k: "open" as SortKey, label: "Abertura" },
                { k: "high" as SortKey, label: "Máxima" },
                { k: "low" as SortKey, label: "Mínima" },
                { k: "close" as SortKey, label: "Fechamento" },
                { k: "change_pct" as SortKey, label: "Var % dia" },
                { k: "max_drop" as SortKey, label: "Pior var %" },
              ].map(({ k, label }) => (
                <th
                  key={k}
                  onClick={() => toggleSort(k)}
                  className="px-4 py-2.5 text-left font-medium cursor-pointer hover:bg-gray-100 select-none whitespace-nowrap"
                >
                  <span className="inline-flex items-center gap-1">
                    {label} <SortIcon k={k} />
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 bg-white">
            {sorted.map((row) => {
              const rec = row.records.find((r) => r.date === selectedDate);
              return (
                <tr key={row.ticker} className="hover:bg-gray-50">
                  <td className="px-4 py-2.5 font-bold">
                    <Link href={`/stocks/${row.ticker}`} className="text-indigo-700 hover:underline">
                      {row.ticker}
                    </Link>
                  </td>
                  <td className="px-4 py-2.5">
                    <SectorBadge sector={row.sector} />
                  </td>
                  <td className="px-4 py-2.5 font-mono text-gray-700">{rec ? fmtBRL(rec.open) : "—"}</td>
                  <td className="px-4 py-2.5 font-mono text-emerald-700">{rec ? fmtBRL(rec.high) : "—"}</td>
                  <td className="px-4 py-2.5 font-mono text-red-600">{rec ? fmtBRL(rec.low) : "—"}</td>
                  <td className="px-4 py-2.5 font-mono font-semibold">{rec ? fmtBRL(rec.close) : "—"}</td>
                  <td className={`px-4 py-2.5 font-semibold ${colorForPct(rec?.change_pct ?? null)}`}>
                    {rec ? <Badge value={rec.change_pct} size="sm" /> : "—"}
                  </td>
                  <td className={`px-4 py-2.5 font-semibold ${colorForPct(row.max_drop)}`}>
                    <Badge value={row.max_drop} size="sm" />
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
