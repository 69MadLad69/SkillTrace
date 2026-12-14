import Link from "next/link";
import { Button } from "@/components/ui/button";
import type { EnrolledCourse } from "../types";

function MasteryRing({ value }: { value: number }) {
  const r = 42;
  const circumference = 2 * Math.PI * r;
  const offset = circumference - (Math.min(100, Math.max(0, value)) / 100) * circumference;
  return (
    <svg viewBox="0 0 100 100" className="h-28 w-28 -rotate-90" aria-hidden>
      <circle cx="50" cy="50" r={r} fill="none" strokeWidth="8" stroke="currentColor" className="text-muted" />
      <circle
        cx="50"
        cy="50"
        r={r}
        fill="none"
        strokeWidth="8"
        strokeLinecap="round"
        stroke="currentColor"
        className="text-emerald-500"
        strokeDasharray={circumference}
        strokeDashoffset={offset}
      />
    </svg>
  );
}

export function ContinueLearning({ course }: { course: EnrolledCourse }) {
  return (
    <section className="rounded-2xl border border-border bg-muted/30 p-6 sm:p-8">
      <div className="flex flex-col items-start gap-6 sm:flex-row sm:items-center sm:justify-between">
        <div className="max-w-xl">
          <p className="text-sm text-muted-foreground">Продовжуйте навчання</p>
          <h2 className="mt-1 text-2xl font-semibold tracking-tight">{course.title}</h2>
          <p className="mt-2 text-sm text-muted-foreground">
            Наступна тема: {course.nextTopic}
          </p>
          <Button asChild className="mt-5">
            <Link href={`/courses/${course.id}`}>Продовжити</Link>
          </Button>
        </div>
        <div className="relative shrink-0">
          <MasteryRing value={course.progress} />
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-2xl font-semibold tabular-nums">{course.progress}%</span>
            <span className="text-xs text-muted-foreground">засвоєно</span>
          </div>
        </div>
      </div>
    </section>
  );
}
