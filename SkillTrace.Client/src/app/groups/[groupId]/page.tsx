"use client";

import { use } from "react";
import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { GroupManageView } from "@/features/groups/components/group-manage-view";
import { GroupMemberView } from "@/features/groups/components/group-member-view";
import { useGroupView } from "@/features/groups/hooks";

export default function GroupPage({ params }: { params: Promise<{ groupId: string }> }) {
  const { groupId } = use(params);
  const { data: view, isLoading, isError } = useGroupView(groupId);

  if (isLoading) {
    return (
      <div className="min-h-screen">
        <SiteHeader />
        <main className="mx-auto max-w-4xl px-4 py-10"><Skeleton className="h-96 rounded-xl" /></main>
      </div>
    );
  }
  if (isError || !view) {
    return (
      <div className="min-h-screen">
        <SiteHeader />
        <main className="mx-auto max-w-4xl px-4 py-16 text-center text-muted-foreground">
          Групу не знайдено або у вас немає доступу.
        </main>
      </div>
    );
  }
  return view.role === "owner"
    ? <GroupManageView groupId={groupId} />
    : <GroupMemberView view={view} />;
}
