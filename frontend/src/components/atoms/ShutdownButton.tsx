"use client";

import { useState } from "react";
import { Power } from "lucide-react";

type Phase = "idle" | "confirming" | "stopping" | "stopped";

export function ShutdownButton() {
  const [phase, setPhase] = useState<Phase>("idle");

  async function handleStop() {
    setPhase("stopping");
    try {
      await fetch("/api/shutdown", { method: "POST" });
    } catch {
      // Esperado — o servidor pode morrer antes da resposta chegar
    }
    setPhase("stopped");
  }

  return (
    <>
      <button
        onClick={() => setPhase("confirming")}
        title="Encerrar servidor"
        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm text-gray-400 hover:text-red-600 hover:bg-red-50 transition-colors cursor-pointer"
      >
        <Power className="w-4 h-4" />
        <span className="hidden sm:inline">Encerrar</span>
      </button>

      {/* Modal de confirmação */}
      {phase === "confirming" && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm"
          onClick={(e) => e.target === e.currentTarget && setPhase("idle")}
        >
          <div className="bg-white rounded-2xl shadow-2xl p-6 w-80 space-y-5">
            <div className="flex items-center gap-3">
              <span className="w-10 h-10 rounded-full bg-red-100 flex items-center justify-center shrink-0">
                <Power className="w-5 h-5 text-red-600" />
              </span>
              <div>
                <p className="font-semibold text-gray-900">Encerrar servidor?</p>
                <p className="text-sm text-gray-500 mt-0.5">
                  O dashboard ficará indisponível até a próxima inicialização.
                </p>
              </div>
            </div>
            <div className="flex gap-2 justify-end">
              <button
                onClick={() => setPhase("idle")}
                className="px-4 py-2 rounded-lg text-sm text-gray-600 hover:bg-gray-100 transition-colors cursor-pointer"
              >
                Cancelar
              </button>
              <button
                onClick={handleStop}
                className="px-4 py-2 rounded-lg text-sm font-semibold bg-red-600 text-white hover:bg-red-700 transition-colors cursor-pointer"
              >
                Encerrar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Overlay de encerramento / encerrado */}
      {(phase === "stopping" || phase === "stopped") && (
        <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-gray-950/95 text-white">
          {phase === "stopping" ? (
            <>
              <div className="w-10 h-10 border-4 border-white/20 border-t-white rounded-full animate-spin mb-5" />
              <p className="text-lg font-semibold">Encerrando servidor…</p>
            </>
          ) : (
            <>
              <div className="w-16 h-16 rounded-full bg-gray-800 flex items-center justify-center mb-5">
                <Power className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-xl font-semibold text-gray-100">Servidor encerrado</p>
              <p className="text-sm text-gray-500 mt-2">Você pode fechar esta aba.</p>
            </>
          )}
        </div>
      )}
    </>
  );
}
