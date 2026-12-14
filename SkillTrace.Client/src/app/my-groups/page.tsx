"use client";

import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { CreateGroupToggle } from "@/features/groups/components/create-group";
import { useMyGroups } from "@/features/groups/hooks";

export default function MyGroupsPage() {
  const { data, isLoading } = useMyGroups();
  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-6 px-4 py-10">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight">Мої групи</h1>
            <p className="mt-1 text-muted-foreground">Групи, якими ви керуєте.</p>
          </div>
          <CreateGroupToggle />
        </div>

        {isLoading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-32 rounded-xl" />)}
          </div>
        ) : (data?.length ?? 0) === 0 ? (
          <p className="rounded-xl border border-dashed border-border p-10 text-center text-sm text-muted-foreground">
            Ви ще не створили жодної групи.
          </p>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data?.map((g) => (
              <Link key={g.id} href={`/my-groups/${g.id}`} className="rounded-xl border border-border p-5 transition-colors hover:border-foreground/25">
                <h3 className="font-semibold">{g.name}</h3>
                <p className="mt-1 line-clamp-2 text-sm text-muted-foreground">{g.description || "Без опису"}</p>
                <div className="mt-4 flex gap-4 text-xs text-muted-foreground">
                  <span>{g.memberCount} учасників</span>
                  <span>{g.courseCount} курсів групі</span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
