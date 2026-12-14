"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { coursesApi } from "./api";

export function usePopularCourses() {
  return useQuery({ queryKey: ["courses", "popular"], queryFn: coursesApi.popular });
}

export function useCategories() {
  return useQuery({ queryKey: ["courses", "categories"], queryFn: coursesApi.categories, staleTime: 60_000 });
}

export function useAllTags() {
  return useQuery({ queryKey: ["courses", "tags"], queryFn: () => coursesApi.tags(""), staleTime: 60_000 });
}

export function useMyCourses(enabled: boolean) {
  return useQuery({ queryKey: ["courses", "enrolled"], queryFn: coursesApi.enrolled, enabled });
}

export function useRecommendedCourses(enabled: boolean) {
  return useQuery({ queryKey: ["courses", "recommended"], queryFn: coursesApi.recommended, enabled });
}

export function useCourse(id: string) {
  return useQuery({ queryKey: ["courses", "detail", id], queryFn: () => coursesApi.detail(id) });
}

export function useEnroll(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => coursesApi.enroll(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["courses", "detail", id] });
      qc.invalidateQueries({ queryKey: ["courses", "enrolled"] });
      qc.invalidateQueries({ queryKey: ["courses", "recommended"] });
    },
  });
}

export function useLeaveCourse(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => coursesApi.leave(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["courses", "detail", id] });
      qc.invalidateQueries({ queryKey: ["courses", "enrolled"] });
      qc.invalidateQueries({ queryKey: ["courses", "recommended"] });
    },
  });
}

import type { SubmitResult } from "./learn-types";

export function useLearnItem(courseId: string, itemId: string) {
  return useQuery({
    queryKey: ["courses", "item", courseId, itemId],
    queryFn: () => coursesApi.item(courseId, itemId),
  });
}

export function useCompleteItem(courseId: string) {
  const qc = useQueryClient();
  const invalidate = () => {
    qc.invalidateQueries({ queryKey: ["courses", "detail", courseId] });
    qc.invalidateQueries({ queryKey: ["courses", "enrolled"] });
  };
  return useMutation({
    mutationFn: (itemId: string) => coursesApi.completeItem(courseId, itemId),
    onSuccess: invalidate,
  });
}

export function useSubmitQuiz(courseId: string, itemId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (answers: Record<string, string[]>): Promise<SubmitResult> =>
      coursesApi.submitQuiz(courseId, itemId, answers),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["courses", "detail", courseId] });
      qc.invalidateQueries({ queryKey: ["courses", "enrolled"] });
    },
  });
}

export function useCourseSearch(params: { q?: string; tags?: string; category?: string; visibility?: string; mine?: boolean }) {
  return useQuery({
    queryKey: ["catalog", "search", params],
    queryFn: () => coursesApi.search(params),
  });
}

export function useCourseMastery(courseId: string, enabled: boolean) {
  return useQuery({
    queryKey: ["courses", "mastery", courseId],
    queryFn: () => coursesApi.mastery(courseId),
    enabled,
  });
}
