"use client";

import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { AnalysisView } from "@/features/knowledge/components/analysis-view";
import { useMyKnowledge } from "@/features/knowledge/hooks";

export default function KnowledgePage() {
  const { data, isLoading, isError } = useMyKnowledge();
  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-4xl space-y-8 px-4 py-10">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Аналіз знань</h1>
          <p className="mt-1 text-muted-foreground">
            Оцінка засвоєння за темами на основі ваших відповідей. Для кожної теми наведено
            оцінки обох алгоритмів — BKT та IRT.
          </p>
        </div>
        {isLoading ? (
          <Skeleton className="h-96 rounded-xl" />
        ) : isError || !data ? (
          <p className="text-muted-foreground">Не вдалося завантажити аналіз.</p>
        ) : (
          <AnalysisView data={data} showCompare />
        )}
      </main>
    </div>
  );
}
