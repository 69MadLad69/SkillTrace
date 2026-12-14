"use client";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { ComparisonResult } from "./types";

export function useComparison() {
  return useQuery({
    queryKey: ["research", "comparison"],
    queryFn: () => api.get<ComparisonResult>("/research/comparison").then((r) => r.data),
    staleTime: Infinity,
    refetchInterval: (query) => (query.state.data?.status === "pending" ? 3000 : false),
  });
}
