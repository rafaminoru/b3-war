import { EventMarker } from "@/components/molecules/EventMarker";
import { H3 } from "@/components/atoms/Typography";
import { Crosshair } from "lucide-react";
import type { WarEvent } from "@/types";

interface WarTimelineProps {
  events: WarEvent[];
}

export function WarTimeline({ events }: WarTimelineProps) {
  const sorted = [...events].sort((a, b) => a.date.localeCompare(b.date));

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <H3 className="flex items-center gap-2 mb-5">
        <Crosshair className="w-4 h-4 text-red-600" />
        Linha do Tempo — Conflito Israel × Irã (2025-26)
      </H3>
      <div className="relative pl-6">
        <div className="absolute left-2 top-0 bottom-0 w-0.5 bg-gray-200" />
        <ol className="space-y-4">
          {sorted.map((ev) => (
            <li key={ev.date} className="relative">
              <span
                className={`absolute -left-4 top-3 w-2.5 h-2.5 rounded-full border-2 border-white ${
                  ev.severity === "critical"
                    ? "bg-red-600"
                    : ev.severity === "high"
                    ? "bg-orange-500"
                    : ev.severity === "medium"
                    ? "bg-yellow-400"
                    : "bg-blue-400"
                }`}
              />
              <EventMarker event={ev} />
            </li>
          ))}
        </ol>
      </div>
    </div>
  );
}
