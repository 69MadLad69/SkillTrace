export interface UserStats {
  coursesEnrolled: number;
  lessonsCompleted: number;
  quizzesPassed: number;
  averageMastery: number;
  activeDays: number;
}

export interface HistoryItem {
  id: string;
  kind: "quiz" | "lesson";
  title: string;
  courseTitle: string;
  score: number | null;
  completedAt: string;
}
