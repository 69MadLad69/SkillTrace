import { api } from "@/lib/api/client";
import type { CourseContent } from "./content-types";
import type {
  CourseAnalytics,
  CourseStudent,
  InviteState,
  ManagedCourse,
  ManagedCourseDetail,
  StudentCourseStats,
  StudentFilter,
} from "./types";

export interface CreateCourseBody {
  title: string;
  description: string;
  category?: string;
  visibility: "public" | "private";
  tags: string[];
}

export interface UpdateCourseBody {
  title?: string;
  description?: string;
  category?: string;
  visibility?: "public" | "private";
  tags?: string[];
  isPublished?: boolean;
  aiExplanations?: boolean;
}

export const manageApi = {
  list: () => api.get<ManagedCourse[]>("/my/courses").then((r) => r.data),
  create: (b: CreateCourseBody) => api.post<ManagedCourse>("/my/courses", b).then((r) => r.data),
  detail: (id: string) => api.get<ManagedCourseDetail>(`/my/courses/${id}`).then((r) => r.data),
  update: (id: string, b: UpdateCourseBody) =>
    api.patch<ManagedCourseDetail>(`/my/courses/${id}`, b).then((r) => r.data),
  remove: (id: string) => api.delete(`/my/courses/${id}`).then((r) => r.data),
  analytics: (id: string) =>
    api.get<CourseAnalytics>(`/my/courses/${id}/analytics`).then((r) => r.data),
  students: (id: string, search: string, filter: StudentFilter) =>
    api
      .get<CourseStudent[]>(`/my/courses/${id}/students`, { params: { search, filter } })
      .then((r) => r.data),
  studentStats: (id: string, sid: string) =>
    api.get<StudentCourseStats>(`/my/courses/${id}/students/${sid}`).then((r) => r.data),
  addStudent: (id: string, email: string) =>
    api.post<CourseStudent>(`/my/courses/${id}/students`, { email }).then((r) => r.data),
  removeStudent: (id: string, sid: string) =>
    api.delete(`/my/courses/${id}/students/${sid}`).then((r) => r.data),
  enableInvite: (id: string) =>
    api.post<InviteState>(`/my/courses/${id}/invite`).then((r) => r.data),
  disableInvite: (id: string) =>
    api.delete<InviteState>(`/my/courses/${id}/invite`).then((r) => r.data),
  searchTags: (q: string) => api.get<string[]>("/tags", { params: { q } }).then((r) => r.data),
  createTag: (name: string) => api.post<string>("/tags", { name }).then((r) => r.data),
  getContent: (id: string) =>
    api.get<CourseContent>(`/my/courses/${id}/content`).then((r) => r.data),
  putContent: (id: string, content: CourseContent) =>
    api.put<CourseContent>(`/my/courses/${id}/content`, content).then((r) => r.data),
  getAlgorithm: (id: string) =>
    api.get<string>(`/courses/${id}/algorithm`).then((r) => r.data),
  setAlgorithm: (id: string, algorithm: string) =>
    api.put<string>(`/my/courses/${id}/algorithm`, { algorithm }).then((r) => r.data),
};
