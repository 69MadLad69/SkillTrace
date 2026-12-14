"use client";

import { useMemo, useState } from "react";
import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { FilterBar, ShowMore, SortSelect, sortItems, type SortKey } from "@/components/ui/filter-bar";
import { SuggestPicker } from "@/components/ui/suggest-picker";
import { ManagedCourseCard } from "@/features/manage/components/managed-course-card";
import { CreateCourseToggle } from "@/features/manage/components/create-course-dialog";
import { useMyCreatedCourses } from "@/features/manage/hooks";
import { useAllTags } from "@/features/courses/hooks";

const PAGE = 9;
const typeSelectCls =
  "rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-foreground";

export default function MyCoursesPage() {
  const { data, isLoading } = useMyCreatedCourses();
  const { data: allTags } = useAllTags();
  const [query, setQuery] = useState("");
  const [tag, setTag] = useState("");
  const [vis, setVis] = useState("");
  const [sort, setSort] = useState<SortKey>("newest");
  const [shown, setShown] = useState(PAGE);

  const filtered = useMemo(() => {
    const s = query.trim().toLowerCase();
    const tg = tag.trim().toLowerCase();
    const matched = (data ?? []).filter((c) => {
      if (s && !c.title.toLowerCase().includes(s) && !(c.category ?? "").toLowerCase().includes(s)) return false;
      if (tg && !c.tags.some((t) => t.toLowerCase().includes(tg))) return false;
      if (vis && c.visibility !== vis) return false;
      return true;
    });
    return sortItems(matched, sort);
  }, [data, query, tag, vis, sort]);

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-6 px-4 py-10">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight">Мої курси</h1>
            <p className="mt-1 text-muted-foreground">Курси, які ви створили й ведете.</p>
          </div>
          <CreateCourseToggle />
        </div>

        {isLoading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-44 rounded-xl" />)}
          </div>
        ) : (data?.length ?? 0) === 0 ? (
          <p className="rounded-xl border border-dashed border-border p-10 text-center text-sm text-muted-foreground">
            Ви ще не створили жодного курсу. Натисніть «Новий курс», щоб почати.
          </p>
        ) : (
          <div className="space-y-5">
            <FilterBar
              query={query}
              onQuery={setQuery}
              placeholder="Пошук серед моїх курсів…"
              right={
                <div className="flex flex-wrap items-center gap-2">
                  <SuggestPicker
                    value={tag}
                    onChange={setTag}
                    options={allTags ?? []}
                    placeholder="Тег…"
                    className="w-40"
                  />
                  <select
                    className={typeSelectCls}
                    value={vis}
                    onChange={(e) => setVis(e.target.value)}
                    aria-label="Тип курсу"
                  >
                    <option value="">Усі типи</option>
                    <option value="public">Публічні</option>
                    <option value="private">Приватні</option>
                  </select>
                  <SortSelect value={sort} onChange={setSort} />
                </div>
              }
            />
            {filtered.length === 0 ? (
              <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
                Нічого не знайдено.
              </p>
            ) : (
              <>
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {filtered.slice(0, shown).map((c) => <ManagedCourseCard key={c.id} course={c} />)}
                </div>
                <ShowMore onClick={() => setShown((n) => n + PAGE)} remaining={filtered.length - shown} step={PAGE} />
              </>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
