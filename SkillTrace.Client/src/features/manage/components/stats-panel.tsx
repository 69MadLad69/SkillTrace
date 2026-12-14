"use client";

import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { MasteryHistogram } from "./mastery-histogram";
import { useCourseAnalytics } from "../hooks";

export function StatsPanel({ courseId }: { courseId: string }) {
  const { data, isLoading, isError } = useCourseAnalytics(courseId);

  if (isLoading) return <Skeleton className="h-96 rounded-xl" />;
  if (isError || !data) return <p className="text-muted-foreground">Не вдалося завантажити статистику.</p>;

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Tile label="Студентів" value={data.studentCount} />
        <Tile label="Середнє засвоєння" value={`${data.avgMastery}%`} accent />
        <Tile label="Завершили" value={`${data.completionRate}%`} />
        <Tile label="Тем" value={data.topics.length} />
      </div>

      <section className="rounded-2xl border border-border p-6">
        <h3 className="text-lg font-semibold tracking-tight">Розподіл засвоєння</h3>
        <p className="mt-1 text-sm text-muted-foreground">Скільки студентів у кожному діапазоні.</p>
        <div className="mt-5"><MasteryHistogram data={data.masteryDistribution} /></div>
      </section>

      <section className="rounded-2xl border border-border p-6">
        <h3 className="text-lg font-semibold tracking-tight">Теми за складністю</h3>
        <ul className="mt-4 space-y-4">
          {data.topics.map((t) => (
            <li key={t.topic}>
              <div className="flex items-center justify-between text-sm">
                <span className="font-medium">{t.topic}</span>
                <span className="tabular-nums text-muted-foreground">
                  {t.avgMastery}% · {t.studentsStruggling} у зоні ризику
                </span>
              </div>
              <Progress value={t.avgMastery} className="mt-2" />
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

function Tile({ label, value, accent }: { label: string; value: string | number; accent?: boolean }) {
  return (
    <div className="rounded-xl border border-border p-4">
      <div className={`text-2xl font-semibold tabular-nums ${accent ? "text-emerald-600" : ""}`}>{value}</div>
      <div className="mt-1 text-xs text-muted-foreground">{label}</div>
    </div>
  );
}
