import Link from "next/link";
import { Badge, SectorBadge } from "@/components/atoms/Badge";
import { fmtBRL } from "@/lib/utils";
import type { StockRow } from "@/types";

interface StockCardProps {
  stock: StockRow;
  selectedDate?: string;
}

export function StockCard({ stock, selectedDate }: StockCardProps) {
  const record = selectedDate
    ? stock.records.find((r) => r.date === selectedDate)
    : stock.records[stock.records.length - 1];

  return (
    <Link href={`/stocks/${stock.ticker}`}>
      <div className="bg-white rounded-xl border border-gray-200 p-4 hover:shadow-md transition-shadow cursor-pointer">
        <div className="flex items-start justify-between mb-2">
          <span className="text-base font-bold text-gray-900">{stock.ticker}</span>
          <Badge value={record?.change_pct ?? null} size="sm" />
        </div>
        <div className="text-lg font-semibold text-gray-800 mb-1">
          {record ? fmtBRL(record.close) : "—"}
        </div>
        <SectorBadge sector={stock.sector} />
      </div>
    </Link>
  );
}
