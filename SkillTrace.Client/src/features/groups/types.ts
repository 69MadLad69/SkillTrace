import type { Course } from "@/features/courses/types";

export interface GroupMember {
  id: string;
  fullName: string;
  email: string;
  mastery: number;
  bkt: number;
  irt: number;
}

export interface GroupMemberView {
  id: string;
  fullName: string;
  email: string;
}

export interface GroupSummary {
  id: string;
  name: string;
  description: string;
  ownerName: string;
  memberCount: number;
  courseCount: number;
  role: "owner" | "member";
}

export interface GroupCourse extends Course {
  hidden: boolean;
}

export interface GroupDetail extends GroupSummary {
  members: GroupMember[];
  groupCourses: GroupCourse[];
}

export interface GroupView {
  id: string;
  name: string;
  description: string;
  ownerName: string;
  role: "owner" | "member";
  members: GroupMemberView[];
}

export interface MemberStats {
  id: string;
  fullName: string;
  email: string;
  mastery: number;
  bkt: number;
  irt: number;
  groupCourses: Course[];
  individualCourses: Course[];
}

export interface AssignedCourse extends Course {
  scope: "group" | "individual";
}

export interface CourseProgress {
  courseId: string;
  title: string;
  scope: "group" | "individual";
  progress: number;
}

export interface MemberProgress {
  id: string;
  fullName: string;
  email: string;
  courses: CourseProgress[];
  average: number;
  masteryBkt: number;
  masteryIrt: number;
}
