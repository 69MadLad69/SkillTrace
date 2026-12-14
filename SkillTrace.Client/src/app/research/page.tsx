"use client";

import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { useComparison } from "@/features/research/hooks";

const METRIC_COLS: { key: "accuracy" | "rocAuc" | "precision" | "recall" | "f1"; label: string }[] = [
  { key: "accuracy", label: "Accuracy" },
  { key: "rocAuc", label: "ROC-AUC" },
  { key: "precision", label: "Precision" },
  { key: "recall", label: "Recall" },
  { key: "f1", label: "F1" },
];

export default function ResearchPage() {
  const { data, isLoading, isError } = useComparison();
  const pending = data?.status === "pending";

  const best: Record<string, number> = {};
  if (data && !pending) for (const c of METRIC_COLS) best[c.key] = Math.max(...data.rows.map((r) => r[c.key]));

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-4xl space-y-8 px-4 py-10">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Порівняння алгоритмів</h1>
          <p className="mt-1 text-muted-foreground">
            Порівняльний аналіз BKT та IRT на задачі прогнозу наступної відповіді.
          </p>
        </div>

        {isLoading ? (
          <Skeleton className="h-64 rounded-xl" />
        ) : isError || !data ? (
          <p className="text-muted-foreground">Не вдалося завантажити результати експерименту.</p>
        ) : pending ? (
          <div className="space-y-4">
            <div className="rounded-xl border border-border p-4 text-sm text-muted-foreground">
              Обчислення на даних ({data.source}). Це може зайняти до кількох хвилин для
              великого датасету — результат зʼявиться автоматично.
            </div>
            <Skeleton className="h-64 rounded-xl" />
          </div>
        ) : (
          <>
            <div className="rounded-xl border border-border p-4 text-sm text-muted-foreground">
              Джерело: {data.source}. Студентів: {data.nStudents.toLocaleString("uk-UA")}, взаємодій:{" "}
              {data.interactions.toLocaleString("uk-UA")}.
            </div>

            <div className="overflow-hidden rounded-xl border border-border">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border bg-muted/40 text-left">
                    <th className="p-3 font-medium">Алгоритм</th>
                    {METRIC_COLS.map((c) => <th key={c.key} className="p-3 text-right font-medium">{c.label}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {data.rows.map((r) => (
                    <tr key={r.strategy} className="border-b border-border last:border-0">
                      <td className="p-3 font-medium uppercase">{r.strategy}</td>
                      {METRIC_COLS.map((c) => {
                        const v = r[c.key];
                        const win = Math.abs(v - best[c.key]) < 1e-9;
                        return (
                          <td key={c.key} className={`p-3 text-right tabular-nums ${win ? "font-semibold text-emerald-600" : ""}`}>
                            {v.toFixed(3)}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <section className="rounded-2xl border border-border p-6">
              <h2 className="text-lg font-semibold tracking-tight">ROC-AUC та Accuracy</h2>
              <div className="mt-5 space-y-4">
                {(["rocAuc", "accuracy"] as const).map((key) => (
                  <div key={key}>
                    <div className="mb-1 text-sm text-muted-foreground">{key === "rocAuc" ? "ROC-AUC" : "Accuracy"}</div>
                    <div className="space-y-2">
                      {data.rows.map((r) => (
                        <div key={r.strategy} className="flex items-center gap-3">
                          <span className="w-10 text-xs uppercase text-muted-foreground">{r.strategy}</span>
                          <div className="h-3 flex-1 overflow-hidden rounded-full bg-muted">
                            <div className="h-full rounded-full bg-emerald-500" style={{ width: `${r[key] * 100}%` }} />
                          </div>
                          <span className="w-12 text-right text-xs tabular-nums">{r[key].toFixed(3)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </section>

            <p className="text-xs text-muted-foreground">
              Прогноз наступної відповіді на held-out розбитті за студентами. Джерело
              даних — {data.source}.
            </p>
          </>
        )}
      </main>
    </div>
  );
}
