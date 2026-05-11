import type { B3Data, StockRow } from "@/types";

let cached: B3Data | null = null;

export async function loadB3Data(): Promise<B3Data> {
  if (cached) return cached;
  const res = await fetch("/data/b3.json", { cache: "force-cache" });
  if (!res.ok) throw new Error("Falha ao carregar b3.json");
  cached = await res.json();
  return cached!;
}

export function toStockRows(data: B3Data): StockRow[] {
  return data.tickers
    .filter((t) => data.data[t]?.records?.length > 0)
    .map((t) => ({
      ticker: t,
      sector: data.data[t].sector,
      records: data.data[t].records,
      max_drop: data.data[t].max_drop,
    }));
}

export const DATE_LABELS: Record<string, string> = {
  "2025-12-30": "Dez/25",
  "2026-01-30": "Jan/26",
  "2026-02-27": "Fev/26",
  "2026-03-02": "Mar/26",
  "2026-04-10": "Abr/26",
};
