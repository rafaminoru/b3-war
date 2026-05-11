import { colorForPct, fmtPct } from "@/lib/utils";

interface BadgeProps {
  value: number | null;
  size?: "sm" | "md";
}

export function Badge({ value, size = "md" }: BadgeProps) {
  const px = size === "sm" ? "px-1.5 py-0.5 text-xs" : "px-2 py-1 text-sm";
  return (
    <span className={`inline-block font-semibold rounded ${px} ${colorForPct(value)}`}>
      {fmtPct(value)}
    </span>
  );
}

interface SectorBadgeProps {
  sector: string;
}

export function SectorBadge({ sector }: SectorBadgeProps) {
  return (
    <span className="inline-block px-2 py-0.5 text-xs font-medium rounded-full bg-indigo-100 text-indigo-700">
      {sector}
    </span>
  );
}
