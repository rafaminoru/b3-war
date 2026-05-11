import { readFileSync } from "fs";
import path from "path";
import { DashboardLayout } from "@/components/templates/DashboardLayout";
import { WarTimeline } from "@/components/organisms/WarTimeline";
import { DropRanking } from "@/components/organisms/DropRanking";
import { PriceChart } from "@/components/organisms/PriceChart";
import { H1, H2, Body } from "@/components/atoms/Typography";
import { toStockRows } from "@/lib/data";
import type { B3Data } from "@/types";

function loadData(): B3Data {
  const filePath = path.join(process.cwd(), "public", "data", "b3.json");
  return JSON.parse(readFileSync(filePath, "utf-8"));
}

export default function WarImpactPage() {
  const data = loadData();
  const rows = toStockRows(data);

  // Top 5 quedas para o gráfico comparativo
  const top5drops = [...rows]
    .filter((r) => r.max_drop !== null)
    .sort((a, b) => (a.max_drop ?? 0) - (b.max_drop ?? 0))
    .slice(0, 5);

  // Setores mais afetados
  const sectorImpact = Object.entries(
    rows.reduce<Record<string, { sum: number; count: number }>>((acc, r) => {
      if (r.max_drop == null) return acc;
      acc[r.sector] = acc[r.sector] ?? { sum: 0, count: 0 };
      acc[r.sector].sum += r.max_drop;
      acc[r.sector].count++;
      return acc;
    }, {})
  )
    .map(([sector, { sum, count }]) => ({ sector, avg: sum / count }))
    .sort((a, b) => a.avg - b.avg)
    .slice(0, 6);

  return (
    <DashboardLayout>
      <div className="space-y-8">
        <div>
          <H1>Impacto do Conflito Israel × Irã nas Ações B3</H1>
          <Body className="mt-1">
            Análise das maiores quedas e correlação com eventos do conflito no período Dez/25 – Abr/26.
          </Body>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <WarTimeline events={data.war_events} />
          <DropRanking rows={rows} dates={data.dates} topN={10} />
        </div>

        <div>
          <H2 className="mb-3">Top 5 Maiores Quedas — Evolução Comparada (Base 100)</H2>
          <PriceChart stocks={top5drops} warEvents={data.war_events} showMultiple />
        </div>

        <div>
          <H2 className="mb-3">Impacto Médio por Setor (pior pregão no período)</H2>
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <ul className="space-y-3">
              {sectorImpact.map(({ sector, avg }) => (
                <li key={sector} className="flex items-center gap-3">
                  <span className="w-36 text-sm font-medium text-gray-700 shrink-0">{sector}</span>
                  <div className="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-red-500 h-full rounded-full"
                      style={{ width: `${Math.min(Math.abs(avg) * 8, 100)}%` }}
                    />
                  </div>
                  <span className={`text-sm font-semibold w-16 text-right ${avg < 0 ? "text-red-600" : "text-emerald-600"}`}>
                    {avg >= 0 ? "+" : ""}{avg.toFixed(2)}%
                  </span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
