export function fmtPct(v: number | null | undefined): string {
  if (v == null) return "—";
  return (v >= 0 ? "+" : "") + v.toFixed(2) + "%";
}

export function fmtBRL(v: number | null | undefined): string {
  if (v == null) return "—";
  return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export function fmtDate(iso: string): string {
  const [y, m, d] = iso.split("-");
  return `${d}/${m}/${y}`;
}

export function monthLabel(year: number, month: number): string {
  return new Date(year, month - 1).toLocaleString("pt-BR", { month: "short", year: "2-digit" });
}

export function colorForPct(v: number | null): string {
  if (v == null) return "text-gray-400";
  if (v <= -5) return "text-red-700";
  if (v < -2) return "text-red-500";
  if (v < 0) return "text-orange-500";
  if (v === 0) return "text-gray-500";
  if (v < 2) return "text-emerald-400";
  return "text-emerald-600";
}

export function bgForPct(v: number | null): string {
  if (v == null) return "bg-gray-100";
  if (v <= -5) return "bg-red-100";
  if (v < -2) return "bg-red-50";
  if (v < 0) return "bg-orange-50";
  if (v > 0) return "bg-emerald-50";
  return "bg-gray-50";
}

export function severityColor(severity: string): string {
  switch (severity) {
    case "critical": return "bg-red-600 text-white";
    case "high": return "bg-orange-500 text-white";
    case "medium": return "bg-yellow-400 text-gray-900";
    default: return "bg-blue-400 text-white";
  }
}
