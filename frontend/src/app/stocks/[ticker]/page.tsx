import { readFileSync } from "fs";
import path from "path";
import { notFound } from "next/navigation";
import { DashboardLayout } from "@/components/templates/DashboardLayout";
import { PriceChart } from "@/components/organisms/PriceChart";
import { H1, H2, Body, Caption } from "@/components/atoms/Typography";
import { Badge, SectorBadge } from "@/components/atoms/Badge";
import { fmtBRL, fmtDate, colorForPct } from "@/lib/utils";
import { DATE_LABELS } from "@/lib/data";
import type { B3Data } from "@/types";

function loadData(): B3Data {
  const filePath = path.join(process.cwd(), "public", "data", "b3.json");
  return JSON.parse(readFileSync(filePath, "utf-8"));
}

export async function generateStaticParams() {
  const data = loadData();
  return data.tickers.map((ticker) => ({ ticker }));
}

interface Props {
  params: Promise<{ ticker: string }>;
}

export default async function StockDetailPage({ params }: Props) {
  const { ticker } = await params;
  const data = loadData();
  const tickerData = data.data[ticker];

  if (!tickerData || tickerData.records.length === 0) {
    notFound();
  }

  const row = { ticker, sector: tickerData.sector, records: tickerData.records, max_drop: tickerData.max_drop };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <div>
            <H1>{ticker}</H1>
            <div className="flex items-center gap-2 mt-1">
              <SectorBadge sector={tickerData.sector} />
              <Body>Pior variação no período:</Body>
              <Badge value={tickerData.max_drop} />
            </div>
          </div>
        </div>

        <div>
          <H2 className="mb-3">Evolução do Preço (Base 100)</H2>
          <PriceChart stocks={[row]} warEvents={data.war_events} />
        </div>

        <div>
          <H2 className="mb-3">Tabela OHLC — 5 Pregões</H2>
          <div className="overflow-x-auto rounded-xl border border-gray-200">
            <table className="min-w-full text-sm bg-white">
              <thead className="bg-gray-50 text-gray-600">
                <tr>
                  {["Data", "Abertura", "Máxima", "Mínima", "Fechamento", "Var % dia"].map((h) => (
                    <th key={h} className="px-4 py-2.5 text-left font-medium">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {tickerData.records.map((r) => (
                  <tr key={r.date} className="hover:bg-gray-50">
                    <td className="px-4 py-2.5">
                      <span className="font-medium">{DATE_LABELS[r.date] ?? fmtDate(r.date)}</span>
                      <Caption className="block">{fmtDate(r.date)}</Caption>
                    </td>
                    <td className="px-4 py-2.5 font-mono">{fmtBRL(r.open)}</td>
                    <td className="px-4 py-2.5 font-mono text-emerald-700">{fmtBRL(r.high)}</td>
                    <td className="px-4 py-2.5 font-mono text-red-600">{fmtBRL(r.low)}</td>
                    <td className="px-4 py-2.5 font-mono font-semibold">{fmtBRL(r.close)}</td>
                    <td className={`px-4 py-2.5 font-semibold ${colorForPct(r.change_pct)}`}>
                      <Badge value={r.change_pct} size="sm" />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
