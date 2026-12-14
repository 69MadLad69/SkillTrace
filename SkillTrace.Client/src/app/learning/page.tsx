"use client";

import { useMemo, useState } from "react";
import { SiteHeader } from "@/components/layout/site-header";
import { CourseCard } from "@/features/courses/components/course-card";
import { CourseSection } from "@/features/courses/components/course-section";
import { FilterBar, ShowMore, SortSelect, sortItems, type SortKey } from "@/components/ui/filter-bar";
import { useMyCourses, useRecommendedCourses } from "@/features/courses/hooks";
import type { EnrolledCourse } from "@/features/courses/types";

const PAGE = 6;

function match(c: EnrolledCourse, q: string) {
  const s = q.trim().toLowerCase();
  return !s || c.title.toLowerCase().includes(s) || c.category.toLowerCase().includes(s);
}

export default function LearningPage() {
  const enrolled = useMyCourses(true);
  const recommended = useRecommendedCourses(true);
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<SortKey>("newest");
  const [activeShown, setActiveShown] = useState(PAGE);
  const [doneShown, setDoneShown] = useState(PAGE);

  const active = useMemo(
    () => sortItems((enrolled.data ?? []).filter((c) => c.progress < 100 && match(c, query)), sort),
    [enrolled.data, query, sort],
  );
  const completed = useMemo(
    () => sortItems((enrolled.data ?? []).filter((c) => c.progress >= 100 && match(c, query)), sort),
    [enrolled.data, query, sort],
  );

  const enrolledIds = new Set(enrolled.data?.map((c) => c.id));
  const suggested = recommended.data?.filter((c) => !enrolledIds.has(c.id)) ?? [];

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-12 px-4 py-10">
        <div className="space-y-4">
          <h1 className="text-3xl font-semibold tracking-tight">Навчання</h1>
          <FilterBar query={query} onQuery={setQuery} placeholder="Пошук серед моїх курсів…"
                     right={<SortSelect value={sort} onChange={setSort} />} />
        </div>

        <CourseSection
          title="Зараз навчаюсь"
          isLoading={enrolled.isLoading}
          isEmpty={!enrolled.isLoading && active.length === 0}
          emptyMessage="Немає курсів у процесі. Оберіть щось із запропонованого нижче."
        >
          {active.slice(0, activeShown).map((c) => <CourseCard key={c.id} course={c} />)}
        </CourseSection>
        <ShowMore onClick={() => setActiveShown((n) => n + PAGE)} remaining={active.length - activeShown} step={PAGE} />

        <CourseSection
          title="Пройдені"
          isLoading={enrolled.isLoading}
          isEmpty={!enrolled.isLoading && completed.length === 0}
          emptyMessage="Тут зʼявляться курси, які ви завершите."
        >
          {completed.slice(0, doneShown).map((c) => <CourseCard key={c.id} course={c} />)}
        </CourseSection>
        <ShowMore onClick={() => setDoneShown((n) => n + PAGE)} remaining={completed.length - doneShown} step={PAGE} />

        {suggested.length > 0 && (
          <CourseSection title="Рекомендовано для вас" isLoading={recommended.isLoading}>
            {suggested.map((c) => <CourseCard key={c.id} course={c} />)}
          </CourseSection>
        )}
      </main>
    </div>
  );
}
