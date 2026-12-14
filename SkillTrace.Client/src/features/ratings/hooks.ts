"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ratingsApi } from "./api";

export function useReviews(courseId: string) {
  return useQuery({ queryKey: ["ratings", courseId], queryFn: () => ratingsApi.reviews(courseId) });
}

export function useRate(courseId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: { stars: number; comment: string }) => ratingsApi.rate(courseId, body),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["ratings", courseId] });
      qc.invalidateQueries({ queryKey: ["courses", "detail", courseId] });
    },
  });
}
