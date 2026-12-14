"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { manageApi, type CreateCourseBody, type UpdateCourseBody } from "./api";
import type { StudentFilter } from "./types";

export function useMyCreatedCourses() {
  return useQuery({ queryKey: ["manage", "courses"], queryFn: manageApi.list });
}

export function useCreateCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (b: CreateCourseBody) => manageApi.create(b),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["manage", "courses"] }),
  });
}

export function useManagedCourse(id: string) {
  return useQuery({ queryKey: ["manage", "detail", id], queryFn: () => manageApi.detail(id) });
}

export function useUpdateCourse(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (b: UpdateCourseBody) => manageApi.update(id, b),
    onSuccess: (data) => {
      qc.setQueryData(["manage", "detail", id], data);
      qc.invalidateQueries({ queryKey: ["manage", "courses"] });
    },
  });
}

export function useDeleteCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => manageApi.remove(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["manage", "courses"] }),
  });
}

export function useCourseAnalytics(id: string) {
  return useQuery({ queryKey: ["manage", "analytics", id], queryFn: () => manageApi.analytics(id) });
}

export function useCourseStudents(id: string, search: string, filter: StudentFilter) {
  return useQuery({
    queryKey: ["manage", "students", id, search, filter],
    queryFn: () => manageApi.students(id, search, filter),
  });
}

export function useStudentStats(id: string, sid: string | null) {
  return useQuery({
    queryKey: ["manage", "student", id, sid],
    queryFn: () => manageApi.studentStats(id, sid as string),
    enabled: sid !== null,
  });
}

export function useInvite(id: string) {
  const qc = useQueryClient();
  const refresh = (data: unknown) =>
    qc.setQueryData(["manage", "detail", id], (prev: Record<string, unknown> | undefined) =>
      prev ? { ...prev, invite: data } : prev,
    );
  const enable = useMutation({ mutationFn: () => manageApi.enableInvite(id), onSuccess: refresh });
  const disable = useMutation({ mutationFn: () => manageApi.disableInvite(id), onSuccess: refresh });
  return { enable, disable };
}

export function useRemoveStudent(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (sid: string) => manageApi.removeStudent(id, sid),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["manage", "students", id] }),
  });
}

export function useAddStudent(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (email: string) => manageApi.addStudent(id, email),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["manage", "students", id] }),
  });
}

import type { CourseContent } from "./content-types";

export function useCourseContent(id: string) {
  return useQuery({ queryKey: ["manage", "content", id], queryFn: () => manageApi.getContent(id) });
}

export function useSaveContent(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (content: CourseContent) => manageApi.putContent(id, content),
    onSuccess: (data) => {
      qc.setQueryData(["manage", "content", id], data);
      qc.invalidateQueries({ queryKey: ["courses", "detail", id] });
    },
  });
}

export function useCourseAlgorithm(id: string) {
  return useQuery({ queryKey: ["manage", "algorithm", id], queryFn: () => manageApi.getAlgorithm(id) });
}
export function useSetAlgorithm(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (algorithm: string) => manageApi.setAlgorithm(id, algorithm),
    onSuccess: (algo) => qc.setQueryData(["manage", "algorithm", id], algo),
  });
}
