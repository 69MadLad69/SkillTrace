"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { teacherApi } from "./api";

export function useTeacherCourses() {
  return useQuery({ queryKey: ["teacher", "courses"], queryFn: teacherApi.courses });
}

export function useCourseAnalytics(id: string) {
  return useQuery({
    queryKey: ["teacher", "analytics", id],
    queryFn: () => teacherApi.analytics(id),
  });
}

export function useCreateCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: teacherApi.create,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["teacher", "courses"] }),
  });
}

export function useDeleteCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => teacherApi.remove(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["teacher", "courses"] }),
  });
}
