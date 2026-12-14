"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { useCourseStudents, useStudentStats, useRemoveStudent, useAddStudent } from "../hooks";
import type { StudentFilter } from "../types";

const FILTERS: { value: StudentFilter; label: string }[] = [
  { value: "all", label: "Усі" },
  { value: "active", label: "Активні" },
  { value: "at_risk", label: "У зоні ризику" },
  { value: "completed", label: "Завершили" },
];

function statusBadge(status: string) {
  if (status === "completed") return <Badge tone="success">Завершив</Badge>;
  if (status === "at_risk") return <Badge tone="muted">У зоні ризику</Badge>;
  return <Badge tone="neutral">Активний</Badge>;
}

export function StudentsPanel({ courseId }: { courseId: string }) {
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<StudentFilter>("all");
  const [openId, setOpenId] = useState<string | null>(null);

  const { data, isLoading } = useCourseStudents(courseId, search, filter);
  const remove = useRemoveStudent(courseId);
  const add = useAddStudent(courseId);
  const [email, setEmail] = useState("");

  const addStudent = () => {
    const e = email.trim().toLowerCase();
    if (e.length < 3) return;
    add.mutate(e, { onSuccess: () => setEmail("") });
  };

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-border p-4">
        <div className="text-sm font-medium">Додати студента за поштою</div>
        <div className="mt-2 flex gap-2">
          <Input
            placeholder="пошта студента, напр. student@demo.io"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && addStudent()}
          />
          <Button onClick={addStudent} disabled={add.isPending || email.trim().length < 3}>
            {add.isPending ? "Додаємо…" : "Додати"}
          </Button>
        </div>
        {add.isError && <p className="mt-2 text-sm text-destructive">Користувача з такою поштою не знайдено.</p>}
        {add.isSuccess && <p className="mt-2 text-sm text-emerald-600">Студента додано.</p>}
      </div>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <Input
          placeholder="Пошук за імʼям або поштою…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="sm:max-w-xs"
        />
        <div className="flex flex-wrap gap-1.5">
          {FILTERS.map((f) => (
            <button
              key={f.value}
              onClick={() => setFilter(f.value)}
              className={`rounded-full px-3 py-1 text-sm transition-colors ${
                filter === f.value ? "bg-secondary text-secondary-foreground" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </div>

      {isLoading ? (
        <Skeleton className="h-64 rounded-xl" />
      ) : (data?.length ?? 0) === 0 ? (
        <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          Студентів не знайдено.
        </p>
      ) : (
        <ul className="divide-y divide-border rounded-xl border border-border">
          {data?.map((s) => (
            <li key={s.id}>
              <div className="flex items-center justify-between gap-3 p-4">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="truncate font-medium">{s.fullName}</span>
                    {statusBadge(s.status)}
                  </div>
                  <div className="truncate text-xs text-muted-foreground">{s.email}</div>
                </div>
                <div className="flex shrink-0 items-center gap-3">
                  <span className="tabular-nums text-sm font-medium text-emerald-600">{s.mastery}%</span>
                  <Button variant="ghost" size="sm" onClick={() => setOpenId(openId === s.id ? null : s.id)}>
                    {openId === s.id ? "Згорнути" : "Статистика"}
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-destructive"
                    onClick={() => remove.mutate(s.id)}
                    disabled={remove.isPending}
                  >
                    Видалити
                  </Button>
                </div>
              </div>
              {openId === s.id && <StudentDetail courseId={courseId} studentId={s.id} />}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function StudentDetail({ courseId, studentId }: { courseId: string; studentId: string }) {
  const { data, isLoading } = useStudentStats(courseId, studentId);
  if (isLoading) return <div className="px-4 pb-4"><Skeleton className="h-28 rounded-lg" /></div>;
  if (!data) return null;
  return (
    <div className="space-y-4 border-t border-border bg-muted/30 p-4">
      <div className="flex gap-6 text-sm">
        <span>Засвоєння: <b className="text-emerald-600">{data.overallMastery}%</b></span>
        <span>Уроків: <b>{data.lessonsCompleted}</b></span>
        <span>Тестів: <b>{data.quizzesPassed}</b></span>
      </div>
      <ul className="space-y-3">
        {data.topics.map((t) => (
          <li key={t.topic}>
            <div className="flex items-center justify-between text-sm">
              <span>{t.topic}</span>
              <span className="tabular-nums text-muted-foreground">{t.avgMastery}%</span>
            </div>
            <Progress value={t.avgMastery} className="mt-1.5" />
          </li>
        ))}
      </ul>
    </div>
  );
}
