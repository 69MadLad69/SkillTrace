"use client";

import { useMemo, useState } from "react";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { ShowMore } from "@/components/ui/filter-bar";
import type { KnowledgeAnalysis, SkillMastery } from "../types";

type CourseSort = "newest" | "oldest" | "title";
const COURSES_PAGE = 4;

function tone(m: number): string {
  if (m >= 70) return "text-emerald-600";
  if (m < 40) return "text-destructive";
  return "text-amber-600";
}

type SortKey = "mastery-asc" | "mastery-desc" | "name";
type FilterKey = "all" | "weak" | "needs" | "mastered";

function SkillRow({ s, showCompare }: { s: SkillMastery; showCompare: boolean }) {
  return (
    <li>
      <div className="flex items-center justify-between text-sm">
        <span>{s.title}</span>
        <span className={`tabular-nums ${tone(s.mastery)}`}>{s.mastery}%</span>
      </div>
      <Progress value={s.mastery} className="mt-1.5" />
      {showCompare && (
        <div className="mt-1 flex gap-4 text-xs text-muted-foreground">
          <span>BKT: <span className="tabular-nums">{s.bkt}%</span></span>
          <span>IRT: <span className="tabular-nums">{s.irt}%</span></span>
        </div>
      )}
    </li>
  );
}

const selectCls =
  "rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-foreground";

function passesFilter(m: number, f: FilterKey): boolean {
  if (f === "weak") return m < 40;
  if (f === "needs") return m >= 40 && m < 70;
  if (f === "mastered") return m >= 70;
  return true;
}

export function AnalysisView({ data, showCompare = true }: { data: KnowledgeAnalysis; showCompare?: boolean }) {
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<SortKey>("mastery-asc");
  const [filter, setFilter] = useState<FilterKey>("all");
  const [courseSort, setCourseSort] = useState<CourseSort>("newest");
  const [coursesShown, setCoursesShown] = useState(COURSES_PAGE);

  const q = query.trim().toLowerCase();

  const sortSkills = useMemo(() => {
    return (skills: SkillMastery[]) => {
      const out = [...skills];
      if (sort === "name") out.sort((a, b) => a.title.localeCompare(b.title, "uk"));
      else if (sort === "mastery-desc") out.sort((a, b) => b.mastery - a.mastery);
      else out.sort((a, b) => a.mastery - b.mastery);
      return out;
    };
  }, [sort]);

  const courses = useMemo(() => {
    return data.courses
      .map((c) => {
        const courseMatch = c.title.toLowerCase().includes(q);
        const skills = sortSkills(
          c.skills.filter(
            (s) =>
              passesFilter(s.mastery, filter) &&
              (q === "" || courseMatch || s.title.toLowerCase().includes(q)),
          ),
        );
        return { ...c, skills };
      })
      .filter((c) => c.skills.length > 0);
  }, [data.courses, q, filter, sortSkills]);

  const orderedCourses = useMemo(() => {
    const out = [...courses];
    if (courseSort === "title") out.sort((a, b) => a.title.localeCompare(b.title, "uk"));
    else if (courseSort === "oldest") out.sort((a, b) => (a.createdAt ?? "").localeCompare(b.createdAt ?? ""));
    else out.sort((a, b) => (b.createdAt ?? "").localeCompare(a.createdAt ?? ""));
    return out;
  }, [courses, courseSort]);

  if (data.courses.length === 0) {
    return <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
      Поки немає даних для аналізу — пройдіть кілька тестів.
    </p>;
  }

  return (
    <div className="space-y-8">
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-border p-4">
          <div className={`text-3xl font-semibold tabular-nums ${tone(data.overall)}`}>{data.overall}%</div>
          <div className="mt-1 text-xs text-muted-foreground">Загальне засвоєння</div>
        </div>
        <div className="rounded-xl border border-border p-4">
          <div className="text-xs font-medium text-muted-foreground">Сильні теми</div>
          <ul className="mt-2 space-y-1 text-sm">
            {data.strengths.map((s) => (
              <li key={s.skillId} className="flex justify-between">
                <span className="truncate">{s.title}</span>
                <span className="tabular-nums text-emerald-600">{s.mastery}%</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-border p-4">
          <div className="text-xs font-medium text-muted-foreground">Потребують уваги</div>
          <ul className="mt-2 space-y-1 text-sm">
            {data.weaknesses.map((s) => (
              <li key={s.skillId} className="flex justify-between">
                <span className="truncate">{s.title}</span>
                <span className="tabular-nums text-destructive">{s.mastery}%</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <Input
          placeholder="Пошук теми або курсу…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="max-w-xs"
        />
        <select className={selectCls} value={filter} onChange={(e) => setFilter(e.target.value as FilterKey)}>
          <option value="all">Усі теми</option>
          <option value="weak">Слабкі (&lt;40%)</option>
          <option value="needs">Потребують уваги (40–69%)</option>
          <option value="mastered">Засвоєні (≥70%)</option>
        </select>
        <select className={selectCls} value={sort} onChange={(e) => setSort(e.target.value as SortKey)}>
          <option value="mastery-asc">Теми: спершу слабкі</option>
          <option value="mastery-desc">Теми: спершу сильні</option>
          <option value="name">Теми: за назвою</option>
        </select>
        <select className={selectCls} value={courseSort} onChange={(e) => setCourseSort(e.target.value as CourseSort)}>
          <option value="newest">Курси: спочатку нові</option>
          <option value="oldest">Курси: спочатку старі</option>
          <option value="title">Курси: за назвою</option>
        </select>
      </div>

      {orderedCourses.length === 0 ? (
        <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          Немає тем за вибраними фільтрами.
        </p>
      ) : (
        <>
        {orderedCourses.slice(0, coursesShown).map((c) => (
          <section key={c.courseId} className="rounded-2xl border border-border p-6">
            <div className="flex items-center justify-between gap-3">
              <h3 className="text-lg font-semibold tracking-tight">{c.title}</h3>
              <div className="flex items-center gap-3 text-sm">
                <span className="text-muted-foreground">BKT <span className={`tabular-nums ${tone(c.overallBkt)}`}>{c.overallBkt}%</span></span>
                <span className="text-muted-foreground">IRT <span className={`tabular-nums ${tone(c.overallIrt)}`}>{c.overallIrt}%</span></span>
                <Badge tone="neutral">актив.: {c.algorithm.toUpperCase()}</Badge>
              </div>
            </div>
            <ul className="mt-4 space-y-4">
              {c.skills.map((s) => <SkillRow key={s.skillId} s={s} showCompare={showCompare} />)}
            </ul>
          </section>
        ))}
        <ShowMore onClick={() => setCoursesShown((n) => n + COURSES_PAGE)} remaining={orderedCourses.length - coursesShown} step={COURSES_PAGE} />
        </>
      )}
    </div>
  );
}
