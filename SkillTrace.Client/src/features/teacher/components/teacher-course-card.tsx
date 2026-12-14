"use client";

import Link from "next/link";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useDeleteCourse } from "../hooks";
import type { TeacherCourse } from "../types";

export function TeacherCourseCard({ course }: { course: TeacherCourse }) {
  const del = useDeleteCourse();
  const [confirming, setConfirming] = useState(false);

  return (
    <div className="flex flex-col rounded-xl border border-border p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="truncate text-base font-semibold">{course.title}</h3>
          <span className="text-xs text-muted-foreground">{course.category}</span>
        </div>
        <Badge tone={course.isPublished ? "success" : "muted"}>
          {course.isPublished ? "Опубліковано" : "Чернетка"}
        </Badge>
      </div>

      <div className="mt-4 grid grid-cols-3 gap-2 text-center">
        <div className="rounded-lg bg-muted/50 p-2">
          <div className="text-lg font-semibold tabular-nums">{course.studentCount}</div>
          <div className="text-xs text-muted-foreground">студентів</div>
        </div>
        <div className="rounded-lg bg-muted/50 p-2">
          <div className="text-lg font-semibold tabular-nums text-emerald-600">{course.avgMastery}%</div>
          <div className="text-xs text-muted-foreground">засвоєння</div>
        </div>
        <div className="rounded-lg bg-muted/50 p-2">
          <div className="text-lg font-semibold tabular-nums">{course.lessonCount}</div>
          <div className="text-xs text-muted-foreground">уроків</div>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        <Button asChild size="sm" variant="outline">
          <Link href={`/teacher/courses/${course.id}/analytics`}>Статистика</Link>
        </Button>
        <Button asChild size="sm" variant="outline">
          <Link href={`/teacher/courses/${course.id}/edit`}>Редагувати</Link>
        </Button>
        {confirming ? (
          <span className="flex items-center gap-2">
            <Button
              size="sm"
              variant="ghost"
              className="text-destructive"
              onClick={() => del.mutate(course.id)}
              disabled={del.isPending}
            >
              {del.isPending ? "Видаляємо…" : "Підтвердити"}
            </Button>
            <Button size="sm" variant="ghost" onClick={() => setConfirming(false)}>
              Скасувати
            </Button>
          </span>
        ) : (
          <Button size="sm" variant="ghost" className="text-destructive" onClick={() => setConfirming(true)}>
            Видалити
          </Button>
        )}
      </div>
    </div>
  );
}
