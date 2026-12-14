"use client";

import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import type { ManagedCourse } from "../types";

export function ManagedCourseCard({ course }: { course: ManagedCourse }) {
  return (
    <Link
      href={`/my-courses/${course.id}`}
      className="flex flex-col rounded-xl border border-border p-5 transition-colors hover:border-foreground/25"
    >
      <div className="flex items-start justify-between gap-3">
        <h3 className="min-w-0 truncate text-base font-semibold">{course.title}</h3>
        <div className="flex shrink-0 gap-1.5">
          <Badge tone={course.visibility === "private" ? "muted" : "neutral"}>
            {course.visibility === "private" ? "Приватний" : "Публічний"}
          </Badge>
          <Badge tone={course.isPublished ? "success" : "muted"}>
            {course.isPublished ? "Опубліковано" : "Чернетка"}
          </Badge>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-3 gap-2 text-center">
        <Stat value={course.studentCount} label="студентів" />
        <Stat value={`${course.avgMastery}%`} label="засвоєння" accent />
        <Stat value={course.lessonCount} label="уроків" />
      </div>
    </Link>
  );
}

function Stat({ value, label, accent }: { value: string | number; label: string; accent?: boolean }) {
  return (
    <div className="rounded-lg bg-muted/50 p-2">
      <div className={`text-lg font-semibold tabular-nums ${accent ? "text-emerald-600" : ""}`}>{value}</div>
      <div className="text-xs text-muted-foreground">{label}</div>
    </div>
  );
}
