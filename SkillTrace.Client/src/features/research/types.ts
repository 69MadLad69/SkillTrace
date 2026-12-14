export interface ComparisonRow {
  strategy: string;
  nPredictions: number;
  accuracy: number;
  rocAuc: number;
  precision: number;
  recall: number;
  f1: number;
}
export interface ComparisonResult {
  source: string;
  nStudents: number;
  interactions: number;
  rows: ComparisonRow[];
  status: "ready" | "pending";
}
