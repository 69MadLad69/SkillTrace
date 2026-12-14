"use client";

import { SiteHeader } from "@/components/layout/site-header";
import { CourseCard } from "@/features/courses/components/course-card";
import { CourseSection } from "@/features/courses/components/course-section";
import { useMyCourses, useRecommendedCourses } from "@/features/courses/hooks";

export default function MyCoursesPage() {
  const enrolled = useMyCourses(true);
  const recommended = useRecommendedCourses(true);

  const active = enrolled.data?.filter((c) => c.progress < 100) ?? [];
  const completed = enrolled.data?.filter((c) => c.progress >= 100) ?? [];

  const enrolledIds = new Set(enrolled.data?.map((c) => c.id));
  const suggested = recommended.data?.filter((c) => !enrolledIds.has(c.id)) ?? [];

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-12 px-4 py-10">
        <h1 className="text-3xl font-semibold tracking-tight">Мої курси</h1>

        <CourseSection
          title="Зараз навчаюсь"
          isLoading={enrolled.isLoading}
          isEmpty={!enrolled.isLoading && active.length === 0}
          emptyMessage="Ви ще не почали жодного курсу. Оберіть щось із запропонованого нижче."
        >
          {active.map((c) => <CourseCard key={c.id} course={c} />)}
        </CourseSection>

        <CourseSection
          title="Пройдені"
          isLoading={enrolled.isLoading}
          isEmpty={!enrolled.isLoading && completed.length === 0}
          emptyMessage="Тут зʼявляться курси, які ви завершите."
        >
          {completed.map((c) => <CourseCard key={c.id} course={c} />)}
        </CourseSection>

        <CourseSection
          title="Запропоновані"
          isLoading={recommended.isLoading}
          isEmpty={!recommended.isLoading && suggested.length === 0}
          emptyMessage="Поки немає нових рекомендацій."
        >
          {suggested.map((c) => <CourseCard key={c.id} course={c} />)}
        </CourseSection>
      </main>
    </div>
  );
}
