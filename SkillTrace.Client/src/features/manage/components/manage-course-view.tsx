"use client";

import { useState } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { InfoPanel } from "./info-panel";
import { StudentsPanel } from "./students-panel";
import { StatsPanel } from "./stats-panel";
import { ContentPanel } from "./content-panel";
import { ReviewsPanel } from "./reviews-panel";
import { useManagedCourse } from "../hooks";

const TABS = [
  { key: "info", label: "Інформація" },
  { key: "students", label: "Студенти" },
  { key: "stats", label: "Статистика" },
  { key: "content", label: "Зміст" },
  { key: "reviews", label: "Відгуки" },
] as const;
type TabKey = (typeof TABS)[number]["key"];

export function ManageCourseView({ courseId }: { courseId: string }) {
  const [tab, setTab] = useState<TabKey>("info");
  const { data: course, isLoading, isError } = useManagedCourse(courseId);

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-4xl px-4 py-10">
        <Link href="/my-courses" className="text-sm text-muted-foreground hover:text-foreground">
          ← До моїх курсів
        </Link>

        {isLoading ? (
          <Skeleton className="mt-6 h-96 rounded-xl" />
        ) : isError || !course ? (
          <p className="mt-6 text-muted-foreground">Курс не знайдено або він вам не належить.</p>
        ) : (
          <>
            <div className="mt-4 flex flex-wrap items-center gap-3">
              <h1 className="text-3xl font-semibold tracking-tight">{course.title}</h1>
              <Badge tone={course.visibility === "private" ? "muted" : "neutral"}>
                {course.visibility === "private" ? "Приватний" : "Публічний"}
              </Badge>
              <Badge tone={course.isPublished ? "success" : "muted"}>
                {course.isPublished ? "Опубліковано" : "Чернетка"}
              </Badge>
            </div>

            <nav className="mt-6 flex gap-1 border-b border-border">
              {TABS.map((t) => (
                <button
                  key={t.key}
                  onClick={() => setTab(t.key)}
                  className={`-mb-px border-b-2 px-4 py-2 text-sm transition-colors ${
                    tab === t.key
                      ? "border-foreground font-medium text-foreground"
                      : "border-transparent text-muted-foreground hover:text-foreground"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </nav>

            <div className="mt-8">
              {tab === "info" && <InfoPanel course={course} />}
              {tab === "students" && <StudentsPanel courseId={courseId} />}
              {tab === "stats" && <StatsPanel courseId={courseId} />}
              {tab === "content" && <ContentPanel courseId={courseId} />}
              {tab === "reviews" && <ReviewsPanel courseId={courseId} />}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
