import type { Course } from "@/features/courses/types";

export interface TeacherCourse extends Course {
  isPublished: boolean;
  studentCount: number;
  avgMastery: number;
}

export interface SkillBreakdown {
  topic: string;
  avgMastery: number;
  studentsStruggling: number;
}

export interface WeakStudent {
  id: string;
  fullName: string;
  avgMastery: number;
  lastActive: string;
}

export interface CourseAnalytics {
  courseId: string;
  title: string;
  studentCount: number;
  avgMastery: number;
  completionRate: number;
  masteryDistribution: number[];
  topics: SkillBreakdown[];
  weakStudents: WeakStudent[];
}
