import { api } from "@/lib/api/client";
import type {
  AssignedCourse,
  GroupDetail,
  GroupSummary,
  GroupView,
  MemberProgress,
  MemberStats,
} from "./types";

export const groupsApi = {

  myGroups: () => api.get<GroupSummary[]>("/my/groups").then((r) => r.data),
  create: (b: { name: string; description: string }) =>
    api.post<GroupSummary>("/my/groups", b).then((r) => r.data),
  detail: (id: string) => api.get<GroupDetail>(`/my/groups/${id}`).then((r) => r.data),
  update: (id: string, b: { name?: string; description?: string }) =>
    api.patch<GroupDetail>(`/my/groups/${id}`, b).then((r) => r.data),
  remove: (id: string) => api.delete(`/my/groups/${id}`).then((r) => r.data),
  addMember: (id: string, email: string) =>
    api.post<GroupDetail>(`/my/groups/${id}/members`, { email }).then((r) => r.data),
  removeMember: (id: string, memberId: string) =>
    api.delete<GroupDetail>(`/my/groups/${id}/members/${memberId}`).then((r) => r.data),
  assign: (id: string, courseId: string, memberId?: string | null) =>
    api.post<GroupDetail>(`/my/groups/${id}/assign`, { courseId, memberId: memberId ?? null }).then((r) => r.data),
  unassign: (id: string, courseId: string, memberId?: string | null) =>
    api.delete<GroupDetail>(`/my/groups/${id}/assign`, { data: { courseId, memberId: memberId ?? null } }).then((r) => r.data),
  setVisibility: (id: string, courseId: string, hidden: boolean, memberId?: string | null) =>
    api.post<GroupDetail>(`/my/groups/${id}/assign/visibility`, { courseId, memberId: memberId ?? null, hidden }).then((r) => r.data),
  memberStats: (id: string, memberId: string) =>
    api.get<MemberStats>(`/my/groups/${id}/members/${memberId}`).then((r) => r.data),
  progress: (id: string) => api.get<MemberProgress[]>(`/my/groups/${id}/progress`).then((r) => r.data),

  groupsImIn: () => api.get<GroupSummary[]>("/me/groups").then((r) => r.data),
  leave: (id: string) => api.delete(`/me/groups/${id}/membership`).then((r) => r.data),
  view: (id: string) => api.get<GroupView>(`/groups/${id}`).then((r) => r.data),
  myGroupCourses: (id: string) => api.get<AssignedCourse[]>(`/groups/${id}/courses`).then((r) => r.data),
};
