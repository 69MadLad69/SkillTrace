import { api } from "@/lib/api/client";
import type { Course, CourseDetail, EnrolledCourse } from "./types";
import type { StudentItem, SubmitResult, CourseMastery, NextItem } from "./learn-types";

export const coursesApi = {
  popular: () => api.get<Course[]>("/courses/popular").then((r) => r.data),
  enrolled: () => api.get<EnrolledCourse[]>("/courses/enrolled").then((r) => r.data),
  recommended: () => api.get<Course[]>("/courses/recommended").then((r) => r.data),
  detail: (id: string) => api.get<CourseDetail>(`/courses/${id}`).then((r) => r.data),
  enroll: (id: string) => api.post(`/courses/${id}/enroll`).then((r) => r.data),
  leave: (id: string) => api.delete(`/courses/${id}/enroll`).then((r) => r.data),
  joinByToken: (token: string) => api.post<Course>(`/courses/join/${token}`).then((r) => r.data),
  item: (courseId: string, itemId: string) =>
    api.get<StudentItem>(`/courses/${courseId}/items/${itemId}`).then((r) => r.data),
  completeItem: (courseId: string, itemId: string) =>
    api.post<SubmitResult>(`/courses/${courseId}/items/${itemId}/complete`).then((r) => r.data),
  submitQuiz: (courseId: string, itemId: string, answers: Record<string, string[]>) =>
    api.post<SubmitResult>(`/courses/${courseId}/items/${itemId}/submit`, { answers }).then((r) => r.data),
  search: (params: { q?: string; tags?: string; category?: string; visibility?: string; sort?: string; limit?: number; offset?: number }) =>
    api.get<Course[]>("/catalog/search", { params }).then((r) => r.data),
  categories: () => api.get<string[]>("/catalog/categories").then((r) => r.data),
  tags: (q = "") => api.get<string[]>("/tags", { params: { q } }).then((r) => r.data),
  mastery: (courseId: string) =>
    api.get<CourseMastery>(`/courses/${courseId}/mastery`).then((r) => r.data),
  nextItem: (courseId: string) =>
    api.get<NextItem>(`/courses/${courseId}/next`).then((r) => r.data),
  algorithm: (courseId: string) =>
    api.get<string>(`/courses/${courseId}/algorithm`).then((r) => r.data),
};
