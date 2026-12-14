"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { SiteHeader } from "@/components/layout/site-header";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { FilterBar, ShowMore } from "@/components/ui/filter-bar";
import { MemberRow } from "./member-row";
import { CoursePicker } from "./course-picker";
import { useGroup, useGroupMutations, useDeleteGroup, useGroupProgress } from "../hooks";
import { useMemberKnowledge } from "@/features/knowledge/hooks";
import { AnalysisView } from "@/features/knowledge/components/analysis-view";
import type { MemberProgress } from "../types";

const TABS = [
  { key: "members", label: "Учасники" },
  { key: "courses", label: "Курси" },
  { key: "progress", label: "Прогрес" },
] as const;
type TabKey = (typeof TABS)[number]["key"];

export function GroupManageView({ groupId }: { groupId: string }) {
  const router = useRouter();
  const [tab, setTab] = useState<TabKey>("members");
  const { data: group, isLoading, isError } = useGroup(groupId);
  const { addMember, assign, unassign, setVisibility } = useGroupMutations(groupId);
  const del = useDeleteGroup();

  const [email, setEmail] = useState("");
  const [confirming, setConfirming] = useState(false);

  const groupCourseIds = new Set(group?.groupCourses.map((c) => c.id));

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-4xl px-4 py-10">
        <Link href="/groups" className="text-sm text-muted-foreground hover:text-foreground">← До груп</Link>

        {isLoading ? (
          <Skeleton className="mt-6 h-96 rounded-xl" />
        ) : isError || !group ? (
          <p className="mt-6 text-muted-foreground">Групу не знайдено або вона вам не належить.</p>
        ) : (
          <>
            <h1 className="mt-4 text-3xl font-semibold tracking-tight">{group.name}</h1>
            <p className="mt-1 text-muted-foreground">{group.description || "Без опису"}</p>

            <nav className="mt-6 flex gap-1 border-b border-border">
              {TABS.map((t) => (
                <button
                  key={t.key}
                  onClick={() => setTab(t.key)}
                  className={`-mb-px border-b-2 px-4 py-2 text-sm transition-colors ${
                    tab === t.key ? "border-foreground font-medium" : "border-transparent text-muted-foreground hover:text-foreground"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </nav>

            <div className="mt-8">
              {tab === "members" && (
                <section className="space-y-4">
                  <div className="flex gap-2">
                    <Input placeholder="Пошта студента, напр. student@demo.io" value={email} onChange={(e) => setEmail(e.target.value)} />
                    <Button onClick={() => { addMember.mutate(email.trim().toLowerCase()); setEmail(""); }} disabled={addMember.isPending || email.trim().length < 3}>
                      Додати
                    </Button>
                  </div>
                  {addMember.isError && <p className="text-sm text-destructive">Користувача не знайдено або він уже в групі.</p>}
                  {group.members.length === 0 ? (
                    <p className="rounded-xl border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
                      У групі ще немає учасників.
                    </p>
                  ) : (
                    <ul className="divide-y divide-border rounded-xl border border-border">
                      {group.members.map((m) => (
                        <MemberRow key={m.id} groupId={groupId} member={m} groupCourseIds={groupCourseIds} />
                      ))}
                    </ul>
                  )}
                </section>
              )}

              {tab === "courses" && (
                <section className="space-y-6">
                  <div className="space-y-3">
                    <h2 className="font-medium">Призначити курс усій групі</h2>
                    <p className="text-sm text-muted-foreground">Доступні ваші курси та публічні курси платформи.</p>
                    <CoursePicker
                      assignedIds={groupCourseIds}
                      onToggle={(courseId, assigned) =>
                        assigned ? unassign.mutate({ courseId }) : assign.mutate({ courseId })
                      }
                    />
                  </div>

                  <div className="space-y-3">
                    <h2 className="font-medium">Призначені курси ({group.groupCourses.length})</h2>
                    {group.groupCourses.length === 0 ? (
                      <p className="text-sm text-muted-foreground">Поки нічого не призначено.</p>
                    ) : (
                      <ul className="divide-y divide-border rounded-xl border border-border">
                        {group.groupCourses.map((c) => (
                          <li key={c.id} className="flex items-center justify-between gap-3 p-4">
                            <div className="min-w-0">
                              <div className="flex items-center gap-2">
                                <span className="truncate font-medium">{c.title}</span>
                                {c.hidden && <Badge tone="muted">Приховано</Badge>}
                              </div>
                              <div className="text-xs text-muted-foreground">{c.category}</div>
                            </div>
                            <div className="flex shrink-0 items-center gap-2">
                              <Button variant="ghost" size="sm" onClick={() => setVisibility.mutate({ courseId: c.id, hidden: !c.hidden })} disabled={setVisibility.isPending}>
                                {c.hidden ? "Показати" : "Приховати"}
                              </Button>
                              <Button variant="ghost" size="sm" className="text-destructive" onClick={() => unassign.mutate({ courseId: c.id })} disabled={unassign.isPending}>
                                Видалити
                              </Button>
                            </div>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>
                </section>
              )}

              {tab === "progress" && <ProgressTab groupId={groupId} />}
            </div>

            <div className="mt-10 flex items-center justify-between rounded-xl border border-destructive/30 p-4">
              <div>
                <div className="font-medium text-destructive">Видалити групу</div>
                <div className="text-sm text-muted-foreground">Учасники втратять доступ до призначених курсів.</div>
              </div>
              {confirming ? (
                <div className="flex items-center gap-2">
                  <Button variant="ghost" size="sm" className="text-destructive"
                    onClick={() => del.mutate(groupId, { onSuccess: () => router.push("/groups") })} disabled={del.isPending}>
                    {del.isPending ? "Видаляємо…" : "Підтвердити"}
                  </Button>
                  <Button variant="ghost" size="sm" onClick={() => setConfirming(false)}>Скасувати</Button>
                </div>
              ) : (
                <Button variant="outline" size="sm" className="text-destructive" onClick={() => setConfirming(true)}>Видалити</Button>
              )}
            </div>
          </>
        )}
      </main>
    </div>
  );
}

function ProgressTab({ groupId }: { groupId: string }) {
  const { data, isLoading } = useGroupProgress(groupId);
  const [query, setQuery] = useState("");
  const [shown, setShown] = useState(8);
  if (isLoading) return <Skeleton className="h-64 rounded-xl" />;
  if (!data || data.length === 0)
    return <p className="text-sm text-muted-foreground">Немає даних: додайте учасників і призначте курси.</p>;
  const s = query.trim().toLowerCase();
  const filtered = data.filter((m) => !s || m.fullName.toLowerCase().includes(s) || m.email.toLowerCase().includes(s));
  return (
    <div className="space-y-4">
      <FilterBar query={query} onQuery={setQuery} placeholder="Пошук учасника…" />
      {filtered.length === 0 ? (
        <p className="text-sm text-muted-foreground">Нічого не знайдено.</p>
      ) : (
        <>
          {filtered.slice(0, shown).map((m) => <MemberProgressCard key={m.id} groupId={groupId} m={m} />)}
          <ShowMore onClick={() => setShown((n) => n + 8)} remaining={filtered.length - shown} step={8} />
        </>
      )}
    </div>
  );
}

function MemberProgressCard({ groupId, m }: { groupId: string; m: MemberProgress }) {
  const [showKnowledge, setShowKnowledge] = useState(false);
  const knowledge = useMemberKnowledge(groupId, showKnowledge ? m.id : null);
  return (
    <section className="rounded-xl border border-border p-5">
      <div className="flex items-center justify-between">
        <div>
          <div className="font-medium">{m.fullName}</div>
          <div className="text-xs text-muted-foreground">{m.email}</div>
        </div>
        <div className="flex items-center gap-4">
          <div className="text-right">
            <div className="text-lg font-semibold tabular-nums text-emerald-600">{m.average}%</div>
            <div className="text-xs text-muted-foreground">прогрес</div>
          </div>
          <div className="text-right text-xs text-muted-foreground">
            <div>BKT <span className="font-medium tabular-nums text-foreground">{m.masteryBkt}%</span></div>
            <div>IRT <span className="font-medium tabular-nums text-foreground">{m.masteryIrt}%</span></div>
          </div>
          <Button variant="ghost" size="sm" onClick={() => setShowKnowledge((v) => !v)}>
            {showKnowledge ? "Згорнути" : "Аналіз знань"}
          </Button>
        </div>
      </div>

      {m.courses.length === 0 ? (
        <p className="mt-3 text-sm text-muted-foreground">Немає призначених курсів.</p>
      ) : (
        <ul className="mt-4 space-y-3">
          {m.courses.map((c) => (
            <li key={c.courseId + c.scope}>
              <div className="flex items-center justify-between text-sm">
                <span>{c.title} {c.scope === "individual" && <span className="text-xs text-muted-foreground">(особисто)</span>}</span>
                <span className="tabular-nums text-muted-foreground">{c.progress}%</span>
              </div>
              <Progress value={c.progress} className="mt-1.5" />
            </li>
          ))}
        </ul>
      )}

      {showKnowledge && (
        <div className="mt-5 border-t border-border pt-5">
          {knowledge.isLoading ? (
            <Skeleton className="h-48 rounded-xl" />
          ) : knowledge.data ? (
            <AnalysisView data={knowledge.data} showCompare />
          ) : (
            <p className="text-sm text-muted-foreground">Немає даних для аналізу.</p>
          )}
        </div>
      )}
    </section>
  );
}
