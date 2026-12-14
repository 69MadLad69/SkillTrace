"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { groupsApi } from "./api";
import type { GroupDetail } from "./types";

export function useMyGroups() {
  return useQuery({ queryKey: ["groups", "mine"], queryFn: groupsApi.myGroups });
}
export function useGroupsImIn() {
  return useQuery({ queryKey: ["groups", "member-of"], queryFn: groupsApi.groupsImIn });
}
export function useCreateGroup() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: groupsApi.create,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["groups", "mine"] }),
  });
}
export function useGroupView(id: string) {
  return useQuery({ queryKey: ["groups", "view", id], queryFn: () => groupsApi.view(id) });
}
export function useGroup(id: string, enabled = true) {
  return useQuery({ queryKey: ["groups", "detail", id], queryFn: () => groupsApi.detail(id), enabled });
}
export function useDeleteGroup() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => groupsApi.remove(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["groups", "mine"] }),
  });
}
export function useLeaveGroup() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => groupsApi.leave(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["groups", "member-of"] }),
  });
}
export function useGroupProgress(id: string, enabled = true) {
  return useQuery({ queryKey: ["groups", "progress", id], queryFn: () => groupsApi.progress(id), enabled });
}
export function useMemberStats(id: string, memberId: string | null) {
  return useQuery({
    queryKey: ["groups", "member", id, memberId],
    queryFn: () => groupsApi.memberStats(id, memberId as string),
    enabled: memberId !== null,
  });
}
export function useMyGroupCourses(id: string) {
  return useQuery({ queryKey: ["groups", "my-courses", id], queryFn: () => groupsApi.myGroupCourses(id) });
}

export function useGroupMutations(id: string) {
  const qc = useQueryClient();
  const set = (d: GroupDetail) => qc.setQueryData(["groups", "detail", id], d);
  return {
    addMember: useMutation({ mutationFn: (email: string) => groupsApi.addMember(id, email), onSuccess: set }),
    removeMember: useMutation({ mutationFn: (mid: string) => groupsApi.removeMember(id, mid), onSuccess: set }),
    assign: useMutation({
      mutationFn: (v: { courseId: string; memberId?: string | null }) => groupsApi.assign(id, v.courseId, v.memberId),
      onSuccess: set,
    }),
    unassign: useMutation({
      mutationFn: (v: { courseId: string; memberId?: string | null }) => groupsApi.unassign(id, v.courseId, v.memberId),
      onSuccess: set,
    }),
    setVisibility: useMutation({
      mutationFn: (v: { courseId: string; hidden: boolean; memberId?: string | null }) =>
        groupsApi.setVisibility(id, v.courseId, v.hidden, v.memberId),
      onSuccess: set,
    }),
  };
}
