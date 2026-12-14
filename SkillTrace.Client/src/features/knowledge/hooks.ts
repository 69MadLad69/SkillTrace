"use client";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { KnowledgeAnalysis } from "./types";

export function useMyKnowledge(enabled = true) {
  return useQuery({
    queryKey: ["knowledge", "me"],
    queryFn: () => api.get<KnowledgeAnalysis>("/me/knowledge").then((r) => r.data),
    enabled,
  });
}

export function useMemberKnowledge(groupId: string, memberId: string | null) {
  return useQuery({
    queryKey: ["knowledge", "member", groupId, memberId],
    queryFn: () =>
      api.get<KnowledgeAnalysis>(`/my/groups/${groupId}/members/${memberId}/knowledge`).then((r) => r.data),
    enabled: memberId !== null,
  });
}
