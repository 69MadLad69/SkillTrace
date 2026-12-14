import type { Course } from "@/features/courses/types";

export interface ManagedCourse extends Course {
  isPublished: boolean;
  aiExplanations: boolean;
  studentCount: number;
  avgMastery: number;
  memberCount: number;
}

export interface InviteState {
  enabled: boolean;
  url: string | null;
}

export interface ManagedCourseDetail extends ManagedCourse {
  invite: InviteState;
}

export interface CourseStudent {
  id: string;
  fullName: string;
  email: string;
  mastery: number;
  lastActive: string;
  status: "active" | "at_risk" | "completed";
}

export interface SkillBreakdown {
  topic: string;
  avgMastery: number;
  studentsStruggling: number;
}

export interface StudentCourseStats {
  studentId: string;
  fullName: string;
  courseId: string;
  overallMastery: number;
  lessonsCompleted: number;
  quizzesPassed: number;
  topics: SkillBreakdown[];
}

export interface CourseAnalytics {
  courseId: string;
  title: string;
  studentCount: number;
  avgMastery: number;
  completionRate: number;
  masteryDistribution: number[];
  topics: SkillBreakdown[];
}

export type StudentFilter = "all" | "active" | "at_risk" | "completed";
