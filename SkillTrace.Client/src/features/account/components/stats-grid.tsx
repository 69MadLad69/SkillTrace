import { cn } from "@/lib/utils";
import { Skeleton } from "@/components/ui/skeleton";
import type { UserStats } from "../types";

const TILES: { key: keyof UserStats; label: string; mastery?: boolean }[] = [
  { key: "coursesEnrolled", label: "Курсів" },
  { key: "lessonsCompleted", label: "Уроків пройдено" },
  { key: "quizzesPassed", label: "Тестів складено" },
  { key: "averageMastery", label: "Середнє засвоєння", mastery: true },
  { key: "activeDays", label: "Активних днів" },
];

export function StatsGrid({ stats, isLoading }: { stats?: UserStats; isLoading?: boolean }) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
        {TILES.map((t) => <Skeleton key={t.key} className="h-20" />)}
      </div>
    );
  }
  if (!stats) return null;
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
      {TILES.map((t) => (
        <div key={t.key} className="rounded-xl border border-border p-4">
          <div className={cn("text-2xl font-semibold tabular-nums", t.mastery && "text-emerald-600")}>
            {stats[t.key]}
            {t.mastery ? "%" : ""}
          </div>
          <div className="mt-1 text-xs text-muted-foreground">{t.label}</div>
        </div>
      ))}
    </div>
  );
}
