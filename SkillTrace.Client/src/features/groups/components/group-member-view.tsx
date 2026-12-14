"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { FilterBar, ShowMore } from "@/components/ui/filter-bar";
import { CourseCard } from "@/features/courses/components/course-card";
import { useMyGroupCourses } from "../hooks";
import type { GroupView } from "../types";

const MEMBERS_PAGE = 8;

export function GroupMemberView({ view }: { view: GroupView }) {
  const { data: courses, isLoading } = useMyGroupCourses(view.id);
  const [courseQuery, setCourseQuery] = useState("");
  const [membersShown, setMembersShown] = useState(MEMBERS_PAGE);

  const s = courseQuery.trim().toLowerCase();
  const filtered = useMemo(
    () => (courses ?? []).filter((c) => !s || c.title.toLowerCase().includes(s) || c.category.toLowerCase().includes(s)),
    [courses, s],
  );
  const groupWide = filtered.filter((c) => c.scope === "group");
  const individual = filtered.filter((c) => c.scope === "individual");

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-8 px-4 py-10">
        <Link href="/groups" className="text-sm text-muted-foreground hover:text-foreground">← До груп</Link>

        <div>
          <h1 className="text-3xl font-semibold tracking-tight">{view.name}</h1>
          <p className="mt-1 text-muted-foreground">{view.description || "Без опису"}</p>
          <p className="mt-2 text-sm text-muted-foreground">Викладач: {view.ownerName}</p>
        </div>

        <section className="rounded-2xl border border-border p-6">
          <h2 className="text-lg font-semibold tracking-tight">Учасники ({view.members.length})</h2>
          <ul className="mt-4 grid gap-2 sm:grid-cols-2">
            {view.members.slice(0, membersShown).map((m) => (
              <li key={m.id} className="rounded-lg border border-border p-3">
                <div className="font-medium">{m.fullName}</div>
                <div className="text-xs text-muted-foreground">{m.email}</div>
              </li>
            ))}
          </ul>
          <ShowMore onClick={() => setMembersShown((n) => n + MEMBERS_PAGE)}
                    remaining={view.members.length - membersShown} step={MEMBERS_PAGE} />
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold tracking-tight">Курси групи</h2>
          {isLoading ? (
            <Skeleton className="h-40 rounded-xl" />
          ) : (courses?.length ?? 0) === 0 ? (
            <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
              Для цієї групи вам поки не призначили курсів.
            </p>
          ) : (
            <>
              <FilterBar query={courseQuery} onQuery={setCourseQuery} placeholder="Пошук курсів групи…" />
              {filtered.length === 0 ? (
                <p className="rounded-xl border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
                  Нічого не знайдено.
                </p>
              ) : (
                <>
                  {groupWide.length > 0 && (
                    <div className="space-y-3">
                      <div className="flex items-center gap-2 text-sm text-muted-foreground">
                        Для всієї групи <Badge tone="neutral">{groupWide.length}</Badge>
                      </div>
                      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                        {groupWide.map((c) => <CourseCard key={c.id} course={c} />)}
                      </div>
                    </div>
                  )}
                  {individual.length > 0 && (
                    <div className="space-y-3">
                      <div className="flex items-center gap-2 text-sm text-muted-foreground">
                        Призначено особисто вам <Badge tone="success">{individual.length}</Badge>
                      </div>
                      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                        {individual.map((c) => <CourseCard key={c.id} course={c} />)}
                      </div>
                    </div>
                  )}
                </>
              )}
            </>
          )}
        </section>
      </main>
    </div>
  );
}
