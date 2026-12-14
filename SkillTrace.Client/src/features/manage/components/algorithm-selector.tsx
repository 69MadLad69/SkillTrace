"use client";

import { Button } from "@/components/ui/button";
import { useCourseAlgorithm, useSetAlgorithm } from "../hooks";

export function AlgorithmSelector({ courseId }: { courseId: string }) {
  const { data: algo, isLoading } = useCourseAlgorithm(courseId);
  const set = useSetAlgorithm(courseId);
  const current = set.data ?? algo ?? "bkt";

  return (
    <div className="rounded-xl border border-border p-4">
      <div className="font-medium">Алгоритм адаптації</div>
      <p className="mt-1 text-sm text-muted-foreground">
        Який метод knowledge tracing оцінює засвоєння й керує добором матеріалу.
      </p>
      <div className="mt-3 flex gap-2">
        {(["bkt", "irt"] as const).map((a) => (
          <Button
            key={a}
            variant={current === a ? "default" : "outline"}
            size="sm"
            disabled={isLoading || set.isPending}
            onClick={() => set.mutate(a)}
          >
            {a.toUpperCase()}
          </Button>
        ))}
      </div>
    </div>
  );
}
