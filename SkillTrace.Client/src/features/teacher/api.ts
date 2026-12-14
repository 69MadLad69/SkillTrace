import { api } from "@/lib/api/client";
import type { CourseAnalytics, TeacherCourse } from "./types";

export const teacherApi = {
  courses: () => api.get<TeacherCourse[]>("/teacher/courses").then((r) => r.data),
  analytics: (id: string) =>
    api.get<CourseAnalytics>(`/teacher/courses/${id}/analytics`).then((r) => r.data),
  create: (body: { title: string; description: string; category?: string }) =>
    api.post<TeacherCourse>("/teacher/courses", body).then((r) => r.data),
  remove: (id: string) => api.delete(`/teacher/courses/${id}`).then((r) => r.data),
};
