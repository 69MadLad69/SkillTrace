"use client";

import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { useCourseMastery } from "../hooks";

export function MasteryPanel({ courseId, enabled }: { courseId: string; enabled: boolean }) {
  const { data, isLoading } = useCourseMastery(courseId, enabled);
  if (!enabled) return null;
  if (isLoading) return <Skeleton className="h-40 rounded-2xl" />;
  if (!data) return null;

  return (
    <section className="rounded-2xl border border-border p-6">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-lg font-semibold tracking-tight">Ваше засвоєння за темами</h2>
        <Badge tone="neutral">{data.algorithm.toUpperCase()}</Badge>
      </div>
      <p className="mt-1 text-sm text-muted-foreground">
        Оцінка рушія knowledge tracing. Загалом: <b className="text-emerald-600">{data.overall}%</b>
      </p>
      <ul className="mt-4 space-y-3">
        {data.topics.map((t) => (
          <li key={t.topicId}>
            <div className="flex items-center justify-between text-sm">
              <span className={t.topicId === data.weakestTopicId ? "font-medium" : ""}>
                {t.title}
                {t.topicId === data.weakestTopicId && (
                  <span className="ml-2 text-xs text-amber-600">рекомендовано</span>
                )}
              </span>
              <span className="tabular-nums text-muted-foreground">{t.mastery}%</span>
            </div>
            <Progress value={t.mastery} className="mt-1.5" />
          </li>
        ))}
      </ul>
    </section>
  );
}
