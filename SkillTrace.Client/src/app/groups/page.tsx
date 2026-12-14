"use client";

import { useState } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { CreateGroupToggle } from "@/features/groups/components/create-group";
import { useMyGroups, useGroupsImIn, useLeaveGroup } from "@/features/groups/hooks";
import type { GroupSummary } from "@/features/groups/types";

function GroupCard({ g }: { g: GroupSummary }) {
  return (
    <Link href={`/groups/${g.id}`} className="rounded-xl border border-border p-5 transition-colors hover:border-foreground/25">
      <div className="flex items-start justify-between gap-2">
        <h3 className="min-w-0 truncate font-semibold">{g.name}</h3>
        <Badge tone={g.role === "owner" ? "neutral" : "muted"}>{g.role === "owner" ? "Керую" : "Учасник"}</Badge>
      </div>
      <p className="mt-1 line-clamp-2 text-sm text-muted-foreground">{g.description || "Без опису"}</p>
      <div className="mt-4 flex gap-4 text-xs text-muted-foreground">
        <span>{g.memberCount} учасників</span>
        {g.role === "owner" ? <span>{g.courseCount} курсів групі</span> : <span>Викладач: {g.ownerName}</span>}
      </div>
    </Link>
  );
}

function MemberGroupCard({ g }: { g: GroupSummary }) {
  const leave = useLeaveGroup();
  const onLeave = () => {
    if (window.confirm(`Вийти з групи «${g.name}»?`)) leave.mutate(g.id);
  };
  return (
    <div className="flex flex-col rounded-xl border border-border transition-colors hover:border-foreground/25">
      <Link href={`/groups/${g.id}`} className="p-5">
        <div className="flex items-start justify-between gap-2">
          <h3 className="min-w-0 truncate font-semibold">{g.name}</h3>
          <Badge tone="muted">Учасник</Badge>
        </div>
        <p className="mt-1 line-clamp-2 text-sm text-muted-foreground">{g.description || "Без опису"}</p>
        <div className="mt-4 flex gap-4 text-xs text-muted-foreground">
          <span>{g.memberCount} учасників</span>
          <span>Викладач: {g.ownerName}</span>
        </div>
      </Link>
      <div className="flex justify-end border-t border-border px-5 py-3">
        <Button variant="ghost" size="sm" className="text-destructive" onClick={onLeave} disabled={leave.isPending}>
          {leave.isPending ? "Виходимо…" : "Вийти з групи"}
        </Button>
      </div>
    </div>
  );
}

function matches(g: GroupSummary, q: string) {
  const s = q.trim().toLowerCase();
  return !s || g.name.toLowerCase().includes(s) || g.description.toLowerCase().includes(s);
}

export default function GroupsPage() {
  const managed = useMyGroups();
  const memberOf = useGroupsImIn();
  const [q, setQ] = useState("");

  const managedList = (managed.data ?? []).filter((g) => matches(g, q));
  const memberList = (memberOf.data ?? []).filter((g) => matches(g, q));

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-10 px-4 py-10">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <h1 className="text-3xl font-semibold tracking-tight">Групи</h1>
          <Input placeholder="Пошук груп…" value={q} onChange={(e) => setQ(e.target.value)} className="sm:max-w-xs" />
        </div>

        <section className="space-y-4">
          <div className="flex items-center justify-between gap-4">
            <h2 className="text-lg font-semibold tracking-tight">Групи, якими я керую</h2>
            <CreateGroupToggle />
          </div>
          {managed.isLoading ? (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {Array.from({ length: 2 }).map((_, i) => <Skeleton key={i} className="h-32 rounded-xl" />)}
            </div>
          ) : managedList.length === 0 ? (
            <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
              {q ? "Нічого не знайдено." : "Ви ще не створили жодної групи."}
            </p>
          ) : (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {managedList.map((g) => <GroupCard key={g.id} g={g} />)}
            </div>
          )}
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold tracking-tight">Групи, де я учасник</h2>
          {memberOf.isLoading ? (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {Array.from({ length: 2 }).map((_, i) => <Skeleton key={i} className="h-32 rounded-xl" />)}
            </div>
          ) : memberList.length === 0 ? (
            <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
              {q ? "Нічого не знайдено." : "Вас поки не додано до жодної групи."}
            </p>
          ) : (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {memberList.map((g) => <MemberGroupCard key={g.id} g={g} />)}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
