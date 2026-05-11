"""
Busca dados OHLC do yfinance para 32 ações B3 e preenche o xlsx template.
Datas-alvo: 31/12/2025, 30/01/2026, 27/02/2026, 02/03/2026, 10/04/2026
"""

import json
import shutil
from datetime import date, timedelta
from pathlib import Path

import openpyxl
import yfinance as yf

SRC_XLSX = Path(r"C:\Users\rmino\Downloads\historico_mensal_b3_desde_2020.xlsx")
OUT_XLSX = Path(r"C:\Users\rmino\Downloads\historico_mensal_b3_preenchido.xlsx")
OUT_JSON = Path(r"C:\Users\rmino\Documents\b3-war-bi\scripts\b3_data.json")

TICKERS = [
    "B3SA3", "BOVA11", "BBAS3", "BPAC11", "BBDC4", "ITUB4", "ITSA4",
    "VALE3", "WEGE3", "DIRR3", "MRVE3", "CURY3", "CYRE3", "MGLU3",
    "CEAB3", "LREN3", "GUAR3", "CSMG3", "SAPR11", "SBSP3", "COGN3",
    "VAMO3", "SIMH3", "JSLG3", "EMBR3", "ELET3", "PETR4", "PRIO3",
    "CSAN3", "USIM5", "GGBR4", "VIVT3",
]

# (year, month) → target date (usamos o pregão mais próximo disponível)
TARGET_DATES: dict[tuple[int, int], date] = {
    (2025, 12): date(2025, 12, 31),
    (2026, 1):  date(2026, 1, 30),
    (2026, 2):  date(2026, 2, 27),
    (2026, 3):  date(2026, 3, 2),   # 01/03 = domingo → primeiro pregão
    (2026, 4):  date(2026, 4, 10),
}


def row_for(year: int, month: int) -> int:
    """Retorna a linha (1-indexed) do xlsx para o par ano/mês."""
    return 2 + (year - 2020) * 12 + (month - 1)


def nearest_row(df_index, target: date):
    """Retorna o índice pandas mais próximo à data-alvo."""
    target_ts = str(target)
    if target_ts in df_index.astype(str):
        return target_ts
    # busca o pregão anterior mais próximo (até 7 dias)
    for delta in range(1, 8):
        candidate = str(target - timedelta(days=delta))
        if candidate in df_index.astype(str):
            return candidate
    return None


def fetch_ticker(ticker: str) -> dict:
    """Baixa 2 anos de histórico diário; retorna dict date_str→OHLC."""
    try:
        df = yf.download(
            f"{ticker}.SA",
            start="2025-12-01",
            end="2026-04-15",
            auto_adjust=True,
            progress=False,
        )
        if df.empty:
            print(f"  [AVISO] {ticker}: sem dados")
            return {}

        # Achata colunas multinível se necessário
        if isinstance(df.columns, type(df.columns)) and hasattr(df.columns, 'levels'):
            df.columns = df.columns.get_level_values(0)

        result = {}
        for (year, month), target in TARGET_DATES.items():
            idx = nearest_row(df.index, target)
            if idx is None:
                print(f"  [AVISO] {ticker}: sem pregão próximo a {target}")
                continue
            row = df.loc[idx]
            o = float(row["Open"])
            h = float(row["High"])
            l = float(row["Low"])
            c = float(row["Close"])
            chg = round((c - o) / o * 100, 2) if o else 0.0
            result[(year, month)] = {
                "date": idx,
                "open": round(o, 2),
                "high": round(h, 2),
                "low": round(l, 2),
                "close": round(c, 2),
                "change_pct": chg,
            }
        return result
    except Exception as e:
        print(f"  [ERRO] {ticker}: {e}")
        return {}


def fill_xlsx(wb: openpyxl.Workbook, ticker: str, data: dict):
    if ticker not in wb.sheetnames:
        print(f"  [AVISO] Aba '{ticker}' não encontrada no xlsx")
        return
    ws = wb[ticker]
    for (year, month), vals in data.items():
        r = row_for(year, month)
        ws.cell(r, 2).value = vals["open"]
        ws.cell(r, 3).value = vals["high"]
        ws.cell(r, 4).value = vals["low"]
        ws.cell(r, 5).value = vals["close"]
        ws.cell(r, 6).value = vals["change_pct"]


def main():
    shutil.copy(SRC_XLSX, OUT_XLSX)
    wb = openpyxl.load_workbook(OUT_XLSX)

    all_data: dict[str, list] = {}

    for ticker in TICKERS:
        print(f"Buscando {ticker}...")
        data = fetch_ticker(ticker)
        fill_xlsx(wb, ticker, data)

        # Prepara para JSON
        all_data[ticker] = [
            {
                "year": ym[0],
                "month": ym[1],
                **vals,
            }
            for ym, vals in data.items()
        ]

    wb.save(OUT_XLSX)
    print(f"\nxlsx salvo em: {OUT_XLSX}")

    # Exporta JSON intermediário para uso posterior
    json_payload = {
        "tickers": TICKERS,
        "dates": [str(d) for d in TARGET_DATES.values()],
        "data": all_data,
    }
    OUT_JSON.write_text(json.dumps(json_payload, indent=2, ensure_ascii=False))
    print(f"JSON intermediário salvo em: {OUT_JSON}")


if __name__ == "__main__":
    main()
