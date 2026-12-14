"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { COURSE_CATEGORIES } from "@/features/courses/constants";
import { useCourseSearch } from "@/features/courses/hooks";

export function CoursePicker({
  assignedIds,
  disabledIds,
  onToggle,
}: {
  assignedIds: Set<string>;
  disabledIds?: Set<string>;
  onToggle: (courseId: string, assigned: boolean) => void;
}) {
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [visibility, setVisibility] = useState("");
  const [tag, setTag] = useState("");

  const { data, isLoading } = useCourseSearch({
    q: q.trim() || undefined,
    category: category || undefined,
    visibility: visibility || undefined,
    tags: tag.trim() || undefined,
  });

  return (
    <div className="space-y-3">
      <div className="flex flex-col gap-2 sm:flex-row">
        <Input placeholder="Пошук за назвою…" value={q} onChange={(e) => setQ(e.target.value)} className="sm:flex-1" />
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="h-9 rounded-md border border-input bg-transparent px-2 text-sm"
        >
          <option value="">Усі категорії</option>
          {COURSE_CATEGORIES.filter((c) => c !== "Інше").map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select
          value={visibility}
          onChange={(e) => setVisibility(e.target.value)}
          className="h-9 rounded-md border border-input bg-transparent px-2 text-sm"
        >
          <option value="">Будь-який тип</option>
          <option value="public">Публічні</option>
          <option value="private">Приватні</option>
        </select>
        <Input placeholder="Тег…" value={tag} onChange={(e) => setTag(e.target.value)} className="sm:w-28" />
      </div>

      {isLoading ? (
        <Skeleton className="h-24 rounded-lg" />
      ) : (data?.length ?? 0) === 0 ? (
        <p className="rounded-lg border border-dashed border-border p-4 text-center text-sm text-muted-foreground">
          Курсів за вашим запитом не знайдено.
        </p>
      ) : (
        <ul className="max-h-72 space-y-2 overflow-auto rounded-lg border border-border p-2">
          {data?.map((c) => {
            const assigned = assignedIds.has(c.id);
            const locked = disabledIds?.has(c.id) ?? false;
            return (
              <li key={c.id}>
                <button
                  type="button"
                  disabled={locked}
                  onClick={() => onToggle(c.id, assigned)}
                  className={`flex w-full items-center justify-between gap-3 rounded-lg border p-3 text-left text-sm transition-colors ${
                    locked
                      ? "cursor-not-allowed border-border opacity-60"
                      : assigned
                        ? "border-emerald-500 bg-emerald-50 dark:bg-emerald-950/40"
                        : "border-border hover:border-foreground/30"
                  }`}
                  title={locked ? "Уже призначено всій групі" : undefined}
                >
                  <span className="min-w-0">
                    <span className="block truncate font-medium">{c.title}</span>
                    <span className="mt-0.5 flex items-center gap-2 text-xs text-muted-foreground">
                      {c.category}
                      <Badge tone={c.visibility === "private" ? "muted" : "neutral"}>
                        {c.visibility === "private" ? "Приватний" : "Публічний"}
                      </Badge>
                    </span>
                  </span>
                  <span className={`shrink-0 text-sm ${assigned ? "text-emerald-600" : "text-muted-foreground"}`}>
                    {locked ? "— групі" : assigned ? "✓ додано" : "+ додати"}
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
