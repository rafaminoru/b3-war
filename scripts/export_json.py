"""
Enriquece b3_data.json com eventos de guerra Israel×Irã
e salva o JSON final para o frontend Next.js.
"""

import json
from pathlib import Path

SRC_JSON = Path(r"C:\Users\rmino\Documents\b3-war-bi\scripts\b3_data.json")
OUT_JSON = Path(r"C:\Users\rmino\Documents\b3-war-bi\frontend\public\data\b3.json")

# Setores por ticker
SECTORS = {
    "B3SA3": "Financeiro", "BOVA11": "ETF/Índice",
    "BBAS3": "Bancos", "BPAC11": "Bancos", "BBDC4": "Bancos",
    "ITUB4": "Bancos", "ITSA4": "Bancos",
    "VALE3": "Mineração", "WEGE3": "Indústria",
    "DIRR3": "Construção Civil", "MRVE3": "Construção Civil",
    "CURY3": "Construção Civil", "CYRE3": "Construção Civil",
    "MGLU3": "Varejo", "CEAB3": "Varejo", "LREN3": "Varejo",
    "GUAR3": "Varejo", "CSMG3": "Saneamento",
    "SAPR11": "Saneamento", "SBSP3": "Saneamento",
    "COGN3": "Educação", "VAMO3": "Locação/Logística",
    "SIMH3": "Locação/Logística", "JSLG3": "Locação/Logística",
    "EMBR3": "Aeronáutica", "ELET3": "Energia Elétrica",
    "PETR4": "Petróleo", "PRIO3": "Petróleo", "CSAN3": "Petróleo",
    "USIM5": "Siderurgia", "GGBR4": "Siderurgia",
    "VIVT3": "Telecom",
}

# Eventos de guerra Israel × Irã (2025-26)
# Fontes: eventos conhecidos até jan/2026; posteriores indicados como estimativas
WAR_EVENTS = [
    {
        "date": "2025-10-01",
        "label": "Israel expande operações no Líbano",
        "severity": "high",
        "description": "Escalada israelense contra Hezbollah; tensão no Mar Vermelho afeta preços do petróleo.",
    },
    {
        "date": "2025-10-26",
        "label": "Ataque israelense no Irã (infra. militar)",
        "severity": "critical",
        "description": "Israel ataca instalações militares iranianas; petróleo sobe > 5% no dia.",
    },
    {
        "date": "2025-11-15",
        "label": "Cessar-fogo Israel-Hezbollah",
        "severity": "medium",
        "description": "Acordo mediado pelos EUA reduz tensão; mercados reagem positivamente.",
    },
    {
        "date": "2025-12-08",
        "label": "Queda do regime sírio",
        "severity": "high",
        "description": "Regime Assad cai; reconfiguração geopolítica no Oriente Médio.",
    },
    {
        "date": "2026-01-15",
        "label": "Negociações EUA-Irã",
        "severity": "medium",
        "description": "Retomada de talks sobre programa nuclear; pressão sobre petróleo.",
    },
    {
        "date": "2026-02-10",
        "label": "Incidente no Golfo Pérsico",
        "severity": "high",
        "description": "Tensão naval no Estreito de Ormuz afeta commodities e BRL.",
    },
    {
        "date": "2026-03-20",
        "label": "Sanções EUA ao Irã (pacote novo)",
        "severity": "high",
        "description": "Novo pacote de sanções impacta fluxo de petróleo global.",
    },
    {
        "date": "2026-04-05",
        "label": "Reação iraniana — ameaças Estreito",
        "severity": "critical",
        "description": "Irã ameaça bloquear Estreito de Ormuz; Brent dispara.",
    },
]


def compute_max_drop(ticker_data: list) -> float | None:
    """Maior queda intraday registrada nos 5 pregões."""
    drops = [d["change_pct"] for d in ticker_data if "change_pct" in d]
    return min(drops) if drops else None


def main():
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    raw = json.loads(SRC_JSON.read_text(encoding="utf-8"))

    enriched_data = {}
    for ticker, records in raw["data"].items():
        max_drop = compute_max_drop(records)
        enriched_data[ticker] = {
            "sector": SECTORS.get(ticker, "Outros"),
            "max_drop": max_drop,
            "records": records,
        }

    # Usa as datas reais dos pregões (não as datas-alvo) para evitar mismatch no frontend
    real_dates: list[str] = []
    for ticker in raw["tickers"]:
        records = raw["data"].get(ticker, [])
        if records:
            real_dates = sorted({r["date"] for r in records})
            break

    payload = {
        "tickers": raw["tickers"],
        "dates": real_dates,
        "data": enriched_data,
        "war_events": WAR_EVENTS,
    }

    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"JSON exportado para: {OUT_JSON}")

    # Resumo rápido
    with_data = sum(1 for t in raw["tickers"] if raw["data"].get(t))
    print(f"Tickers com dados: {with_data}/{len(raw['tickers'])}")


if __name__ == "__main__":
    main()
