"use client";

import { use } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { MasteryHistogram } from "@/features/teacher/components/mastery-histogram";
import { useCourseAnalytics } from "@/features/teacher/hooks";

export default function CourseAnalyticsPage({
  params,
}: {
  params: Promise<{ courseId: string }>;
}) {
  const { courseId } = use(params);
  const { data, isLoading, isError } = useCourseAnalytics(courseId);

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-4xl space-y-8 px-4 py-10">
        <Link href="/teacher/courses" className="text-sm text-muted-foreground hover:text-foreground">
          ← До моїх курсів
        </Link>

        {isLoading ? (
          <Skeleton className="h-96 rounded-xl" />
        ) : isError || !data ? (
          <p className="text-muted-foreground">Не вдалося завантажити статистику курсу.</p>
        ) : (
          <>
            <div>
              <h1 className="text-3xl font-semibold tracking-tight">{data.title}</h1>
              <p className="mt-1 text-muted-foreground">Аналітика курсу</p>
            </div>

            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <Tile label="Студентів" value={data.studentCount} />
              <Tile label="Середнє засвоєння" value={`${data.avgMastery}%`} accent />
              <Tile label="Завершили" value={`${data.completionRate}%`} />
              <Tile label="Тем" value={data.topics.length} />
            </div>

            <section className="rounded-2xl border border-border p-6">
              <h2 className="text-lg font-semibold tracking-tight">Розподіл засвоєння</h2>
              <p className="mt-1 text-sm text-muted-foreground">Скільки студентів у кожному діапазоні засвоєння.</p>
              <div className="mt-5">
                <MasteryHistogram data={data.masteryDistribution} />
              </div>
            </section>

            <section className="rounded-2xl border border-border p-6">
              <h2 className="text-lg font-semibold tracking-tight">Теми за складністю</h2>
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

            <section className="rounded-2xl border border-border p-6">
              <h2 className="text-lg font-semibold tracking-tight">Студенти, що потребують уваги</h2>
              <ul className="mt-4 divide-y divide-border">
                {data.weakStudents.map((s) => (
                  <li key={s.id} className="flex items-center justify-between py-3">
                    <div>
                      <div className="font-medium">{s.fullName}</div>
                      <div className="text-xs text-muted-foreground">
                        Остання активність: {new Date(s.lastActive).toLocaleDateString("uk-UA", { day: "numeric", month: "long" })}
                      </div>
                    </div>
                    <span className="font-medium tabular-nums text-destructive">{s.avgMastery}%</span>
                  </li>
                ))}
              </ul>
            </section>
          </>
        )}
      </main>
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
