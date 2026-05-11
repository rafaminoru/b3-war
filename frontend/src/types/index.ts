export interface StockRecord {
  year: number;
  month: number;
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  change_pct: number;
}

export interface TickerData {
  sector: string;
  max_drop: number | null;
  records: StockRecord[];
}

export interface WarEvent {
  date: string;
  label: string;
  severity: "low" | "medium" | "high" | "critical";
  description: string;
}

export interface B3Data {
  tickers: string[];
  dates: string[];
  data: Record<string, TickerData>;
  war_events: WarEvent[];
}

export interface StockRow {
  ticker: string;
  sector: string;
  records: StockRecord[];
  max_drop: number | null;
}
