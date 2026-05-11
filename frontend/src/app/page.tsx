import { readFileSync } from "fs";
import path from "path";
import { DashboardLayout } from "@/components/templates/DashboardLayout";
import { StockTable } from "@/components/organisms/StockTable";
import { DropRanking } from "@/components/organisms/DropRanking";
import { H1, Body } from "@/components/atoms/Typography";
import { toStockRows } from "@/lib/data";
import type { B3Data } from "@/types";

function loadData(): B3Data {
  const filePath = path.join(process.cwd(), "public", "data", "b3.json");
  return JSON.parse(readFileSync(filePath, "utf-8"));
}

export default function DashboardPage() {
  const data = loadData();
  const rows = toStockRows(data);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <H1>Painel B3 — Preços Mensais</H1>
          <Body className="mt-1">
            {rows.length}/{data.tickers.length} ações com dados · Dez/25 · Jan/26 · Fev/26 · Mar/26 · Abr/26
          </Body>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
          <div className="xl:col-span-2">
            <StockTable rows={rows} dates={data.dates} />
          </div>
          <div>
            <DropRanking rows={rows} dates={data.dates} topN={10} />
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
