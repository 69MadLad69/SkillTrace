"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { CoursePicker } from "./course-picker";
import type { GroupMember } from "../types";
import { useGroupMutations, useMemberStats } from "../hooks";

export function MemberRow({
  groupId,
  member,
  groupCourseIds,
}: {
  groupId: string;
  member: GroupMember;
  groupCourseIds: Set<string>;
}) {
  const [open, setOpen] = useState(false);
  const { removeMember, assign, unassign } = useGroupMutations(groupId);
  const stats = useMemberStats(groupId, open ? member.id : null);
  const individualIds = new Set(stats.data?.individualCourses.map((c) => c.id));

  return (
    <li>
      <div className="flex items-center justify-between gap-3 p-4">
        <div className="min-w-0">
          <div className="truncate font-medium">{member.fullName}</div>
          <div className="truncate text-xs text-muted-foreground">{member.email}</div>
        </div>
        <div className="flex shrink-0 items-center gap-3">
          <div className="text-right text-xs text-muted-foreground">
            <div>BKT <span className="font-medium tabular-nums text-foreground">{member.bkt}%</span></div>
            <div>IRT <span className="font-medium tabular-nums text-foreground">{member.irt}%</span></div>
          </div>
          <Button variant="ghost" size="sm" onClick={() => setOpen(!open)}>
            {open ? "Згорнути" : "Курси"}
          </Button>
          <Button variant="ghost" size="sm" className="text-destructive" onClick={() => removeMember.mutate(member.id)} disabled={removeMember.isPending}>
            Видалити
          </Button>
        </div>
      </div>

      {open && (
        <div className="space-y-3 border-t border-border bg-muted/30 p-4">
          <p className="text-sm font-medium">Індивідуальні курси для {member.fullName}</p>
          {stats.isLoading ? (
            <Skeleton className="h-24 rounded-lg" />
          ) : (
            <CoursePicker
              assignedIds={individualIds}
              disabledIds={groupCourseIds}
              onToggle={(courseId, assigned) =>
                assigned
                  ? unassign.mutate({ courseId, memberId: member.id })
                  : assign.mutate({ courseId, memberId: member.id })
              }
            />
          )}
        </div>
      )}
    </li>
  );
}
