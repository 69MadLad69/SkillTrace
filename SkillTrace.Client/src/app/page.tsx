"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/lib/auth/auth-context";
import { Button } from "@/components/ui/button";
import { SiteHeader } from "@/components/layout/site-header";
import { CourseCard } from "@/features/courses/components/course-card";
import { CourseSection } from "@/features/courses/components/course-section";
import { ContinueLearning } from "@/features/courses/components/continue-learning";
import { CatalogBrowser } from "@/features/courses/components/catalog-browser";
import { ShowMore, SortSelect, sortItems, type SortKey } from "@/components/ui/filter-bar";
import {
  useMyCourses,
  useRecommendedCourses,
} from "@/features/courses/hooks";

const PAGE = 6;

export default function HomePage() {
  const { status, user } = useAuth();
  const authed = status === "authenticated";

  const mine = useMyCourses(authed);
  const recommended = useRecommendedCourses(authed);

  const [mineSort, setMineSort] = useState<SortKey>("newest");
  const [mineShown, setMineShown] = useState(PAGE);
  const [recShown, setRecShown] = useState(PAGE);

  const mineSorted = useMemo(() => sortItems(mine.data ?? [], mineSort), [mine.data, mineSort]);

  const resume = mine.data?.find((c) => c.progress < 100) ?? mine.data?.[0];
  const firstName = user?.fullName?.split(" ")[0];

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-12 px-4 py-10">
        {authed ? (
          <>
            <div>
              <h1 className="text-3xl font-semibold tracking-tight">
                Вітаємо, {firstName}
              </h1>
              <p className="mt-1 text-muted-foreground">Ось де ви зупинились.</p>
            </div>

            {resume && <ContinueLearning course={resume} />}

            <div className="space-y-4">
              <div className="flex items-center justify-between gap-3">
                <h2 className="text-lg font-semibold tracking-tight">Мої курси</h2>
                {(mine.data?.length ?? 0) > 1 && <SortSelect value={mineSort} onChange={setMineSort} />}
              </div>
              {mine.isLoading ? (
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {Array.from({ length: 3 }).map((_, i) => <div key={i} className="h-40 animate-pulse rounded-xl bg-muted" />)}
                </div>
              ) : (mine.data?.length ?? 0) === 0 ? (
                <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
                  Ви ще не почали жодного курсу. Оберіть щось із каталогу нижче.
                </p>
              ) : (
                <>
                  <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                    {mineSorted.slice(0, mineShown).map((c) => <CourseCard key={c.id} course={c} />)}
                  </div>
                  <ShowMore onClick={() => setMineShown((n) => n + PAGE)} remaining={mineSorted.length - mineShown} step={PAGE} />
                </>
              )}
            </div>

            <CourseSection title="Рекомендовано для вас" isLoading={recommended.isLoading}>
              {recommended.data?.slice(0, recShown).map((c) => <CourseCard key={c.id} course={c} />)}
            </CourseSection>
            <ShowMore onClick={() => setRecShown((n) => n + PAGE)} remaining={(recommended.data?.length ?? 0) - recShown} step={PAGE} />
          </>
        ) : (
          <section className="py-8">
            <h1 className="max-w-2xl text-4xl font-semibold tracking-tight sm:text-5xl">
              Навчання, що підлаштовується під те, що ви вже знаєте
            </h1>
            <p className="mt-4 max-w-xl text-lg text-muted-foreground">
              Платформа оцінює ваш рівень за кожною темою й веде далі саме
              звідти, де ви зараз.
            </p>
            <div className="mt-6 flex gap-3">
              <Button asChild>
                <Link href="/register">Почати навчання</Link>
              </Button>
              <Button asChild variant="outline">
                <Link href="/login">Увійти</Link>
              </Button>
            </div>
          </section>
        )}

        <CatalogBrowser />
      </main>
    </div>
  );
}
