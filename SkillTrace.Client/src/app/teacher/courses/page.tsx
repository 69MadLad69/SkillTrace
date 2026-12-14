"use client";

import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { TeacherCourseCard } from "@/features/teacher/components/teacher-course-card";
import { CreateCourseToggle } from "@/features/teacher/components/create-course-dialog";
import { useTeacherCourses } from "@/features/teacher/hooks";

export default function TeacherCoursesPage() {
  const { data, isLoading } = useTeacherCourses();

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-6 px-4 py-10">
        <div className="flex items-center justify-between gap-4">
          <h1 className="text-3xl font-semibold tracking-tight">Мої курси</h1>
          <CreateCourseToggle />
        </div>

        {isLoading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-56 rounded-xl" />)}
          </div>
        ) : (data?.length ?? 0) === 0 ? (
          <p className="rounded-xl border border-dashed border-border p-10 text-center text-sm text-muted-foreground">
            Ви ще не створили жодного курсу. Натисніть «Новий курс», щоб почати.
          </p>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data?.map((c) => <TeacherCourseCard key={c.id} course={c} />)}
          </div>
        )}
      </main>
    </div>
  );
}
