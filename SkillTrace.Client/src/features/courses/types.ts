export interface Course {
  id: string;
  title: string;
  description: string;
  category: string;
  visibility: "public" | "private";
  tags: string[];
  rating: number;
  ratingCount: number;
  lessonCount: number;
  enrolledCount: number;
  ownerName: string;
  createdAt: string;
}

export interface EnrolledCourse extends Course {
  progress: number;
  nextTopic: string;
}

export type ItemStatus = "completed" | "in_progress" | "not_started";

export interface CourseItem {
  id: string;
  kind: "lesson" | "quiz";
  title: string;
  status: ItemStatus;
}

export interface CourseTopic {
  id: string;
  title: string;
  progress: number | null;
  items: CourseItem[];
}

export interface CourseDetail extends Course {
  enrolled: boolean;
  progress: number | null;
  nextItemId: string | null;
  aiExplanations: boolean;
  isOwner: boolean;
  topics: CourseTopic[];
}
