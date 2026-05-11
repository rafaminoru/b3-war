import { Calendar } from "lucide-react";
import { fmtDate } from "@/lib/utils";
import { DATE_LABELS } from "@/lib/data";

interface DateLabelProps {
  iso: string;
  showIcon?: boolean;
}

export function DateLabel({ iso, showIcon = true }: DateLabelProps) {
  const label = DATE_LABELS[iso] ?? fmtDate(iso);
  return (
    <span className="inline-flex items-center gap-1 text-sm text-gray-700">
      {showIcon && <Calendar className="w-3.5 h-3.5 text-gray-400" />}
      <span className="font-medium">{label}</span>
      <span className="text-xs text-gray-400">({fmtDate(iso)})</span>
    </span>
  );
}
