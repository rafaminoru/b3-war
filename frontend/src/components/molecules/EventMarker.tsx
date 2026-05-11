import { AlertTriangle, Zap, Info, Shield } from "lucide-react";
import { severityColor, fmtDate } from "@/lib/utils";
import type { WarEvent } from "@/types";

interface EventMarkerProps {
  event: WarEvent;
  compact?: boolean;
}

const ICONS = {
  critical: Zap,
  high: AlertTriangle,
  medium: Shield,
  low: Info,
};

export function EventMarker({ event, compact = false }: EventMarkerProps) {
  const Icon = ICONS[event.severity];
  const color = severityColor(event.severity);

  if (compact) {
    return (
      <span
        title={`${fmtDate(event.date)} — ${event.label}`}
        className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-xs font-medium ${color}`}
      >
        <Icon className="w-3 h-3" />
        {event.label.length > 28 ? event.label.slice(0, 28) + "…" : event.label}
      </span>
    );
  }

  return (
    <div className={`flex items-start gap-2 p-3 rounded-lg ${color}`}>
      <Icon className="w-4 h-4 shrink-0 mt-0.5" />
      <div>
        <p className="text-xs font-semibold">{fmtDate(event.date)}</p>
        <p className="text-sm font-bold">{event.label}</p>
        <p className="text-xs opacity-90 mt-0.5">{event.description}</p>
      </div>
    </div>
  );
}
