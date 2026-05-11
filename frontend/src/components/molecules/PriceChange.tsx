import { TrendingDown, TrendingUp, Minus } from "lucide-react";
import { fmtBRL, fmtPct, colorForPct } from "@/lib/utils";
import { Caption } from "@/components/atoms/Typography";

interface PriceChangeProps {
  fromDate: string;
  toDate: string;
  fromPrice: number;
  toPrice: number;
}

export function PriceChange({ fromDate, toDate, fromPrice, toPrice }: PriceChangeProps) {
  const pct = ((toPrice - fromPrice) / fromPrice) * 100;
  const Icon = pct < 0 ? TrendingDown : pct > 0 ? TrendingUp : Minus;

  return (
    <div className="flex items-center gap-2">
      <Icon className={`w-4 h-4 ${colorForPct(pct)}`} />
      <div>
        <span className={`text-sm font-semibold ${colorForPct(pct)}`}>{fmtPct(pct)}</span>
        <Caption className="block">
          {fmtBRL(fromPrice)} → {fmtBRL(toPrice)}
        </Caption>
      </div>
    </div>
  );
}
