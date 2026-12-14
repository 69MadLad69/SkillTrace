import Link from "next/link";
import { Progress } from "@/components/ui/progress";
import type { Course, EnrolledCourse } from "../types";

function isEnrolled(c: Course | EnrolledCourse): c is EnrolledCourse {
  return "progress" in c;
}

export function CourseCard({ course }: { course: Course | EnrolledCourse }) {
  return (
    <Link
      href={`/courses/${course.id}`}
      className="flex flex-col rounded-xl border border-border p-5 transition-colors hover:border-foreground/25"
    >
      <span className="text-xs text-muted-foreground">{course.category}</span>
      <h3 className="mt-1 text-base font-semibold leading-snug">{course.title}</h3>
      <p className="mt-1 line-clamp-2 text-sm text-muted-foreground">
        {course.description}
      </p>
      <div className="mt-4 flex-1" />
      {isEnrolled(course) ? (
        course.progress >= 100 ? (
          <div className="flex items-center gap-1.5 text-sm font-medium text-emerald-600">
            <svg viewBox="0 0 20 20" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="2.5">
              <path d="M4 10l4 4 8-8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            Завершено
          </div>
        ) : (
          <div className="space-y-1.5">
            <div className="flex items-center justify-between text-xs">
              <span className="text-muted-foreground">Далі: {course.nextTopic}</span>
              <span className="font-medium tabular-nums">{course.progress}%</span>
            </div>
            <Progress value={course.progress} />
          </div>
        )
      ) : (
        <div className="flex items-center gap-4 text-xs text-muted-foreground">
          <span>{course.lessonCount} уроків</span>
          <span>{course.enrolledCount.toLocaleString("uk-UA")} студентів</span>
        </div>
      )}
    </Link>
  );
}
