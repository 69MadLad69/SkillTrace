"use client";

import { useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { SiteHeader } from "@/components/layout/site-header";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/lib/auth/auth-context";
import { Stars } from "@/components/ui/stars";
import { CourseOutline } from "./course-outline";
import { MasteryPanel } from "./mastery-panel";
import { AdaptiveContinue } from "./adaptive-continue";
import { CourseReviews } from "@/features/ratings/components/course-reviews";
import { useCourse, useEnroll, useLeaveCourse } from "../hooks";

export function CourseView({ courseId }: { courseId: string }) {
  const { status } = useAuth();
  const authed = status === "authenticated";
  const router = useRouter();
  const { data: course, isLoading, isError } = useCourse(courseId);
  const enroll = useEnroll(courseId);
  const leave = useLeaveCourse(courseId);

  const onLeave = () => {
    if (window.confirm("Залишити курс? Ваш прогрес збережеться, і ви зможете повернутися будь-коли.")) {
      leave.mutate();
    }
  };

  useEffect(() => {
    if (course?.isOwner) router.replace(`/my-courses/${courseId}`);
  }, [course?.isOwner, courseId, router]);

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-4xl px-4 py-10">
        {isLoading ? (
          <div className="space-y-6">
            <Skeleton className="h-36 rounded-2xl" />
            <Skeleton className="h-64 rounded-xl" />
          </div>
        ) : isError || !course ? (
          <div className="py-16 text-center">
            <h1 className="text-2xl font-semibold tracking-tight">Курс не знайдено</h1>
            <Link href="/" className="mt-4 inline-block text-sm underline underline-offset-4">
              На головну
            </Link>
          </div>
        ) : (
          <>
            <header className="rounded-2xl border border-border bg-muted/30 p-6 sm:p-8">
              <div className="flex items-center justify-between gap-3">
                <span className="text-sm text-muted-foreground">{course.category}</span>
                {course.ratingCount > 0 && <Stars value={course.rating} count={course.ratingCount} />}
              </div>
              <h1 className="mt-1 text-3xl font-semibold tracking-tight">{course.title}</h1>
              <p className="mt-2 max-w-2xl text-muted-foreground">{course.description}</p>

              {course.enrolled && course.progress !== null && (
                <div className="mt-5 max-w-sm">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-muted-foreground">Засвоєно</span>
                    <span className="font-medium tabular-nums">{course.progress}%</span>
                  </div>
                  <Progress value={course.progress} className="mt-2" />
                </div>
              )}

              <div className="mt-6">
                {!authed ? (
                  <Button asChild>
                    <Link href={`/login?next=/courses/${course.id}`}>Увійти, щоб почати</Link>
                  </Button>
                ) : course.enrolled ? (
                  <div className="flex flex-wrap items-center gap-3">
                    {course.nextItemId ? (
                      <AdaptiveContinue courseId={course.id} />
                    ) : (
                      <span className="text-sm font-medium text-emerald-600">Курс завершено</span>
                    )}
                    <Button variant="outline" onClick={onLeave} disabled={leave.isPending}>
                      {leave.isPending ? "Виходимо…" : "Залишити курс"}
                    </Button>
                  </div>
                ) : (
                  <Button onClick={() => enroll.mutate()} disabled={enroll.isPending}>
                    {enroll.isPending ? "Записуємо…" : "Записатися на курс"}
                  </Button>
                )}
              </div>
            </header>

            <div className="mt-8">
              <MasteryPanel courseId={course.id} enabled={course.enrolled} />
            </div>

            <section className="mt-8 space-y-4">
              <h2 className="text-lg font-semibold tracking-tight">Програма курсу</h2>
              <CourseOutline course={course} />
            </section>

            <div className="mt-10">
              <CourseReviews courseId={course.id} />
            </div>
          </>
        )}
      </main>
    </div>
  );
}
