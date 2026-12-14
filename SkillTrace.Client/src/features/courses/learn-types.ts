export interface StudentOption {
  id: string;
  text: string;
}

export interface StudentQuestion {
  id: string;
  type: "single" | "multiple" | "open";
  stem: string;
  options: StudentOption[];
}

export interface ItemNav {
  topicTitle: string;
  index: number;
  total: number;
  prevItemId: string | null;
  nextItemId: string | null;
}

export interface StudentItem {
  id: string;
  type: "lesson" | "quiz" | "file" | "video";
  title: string;
  content: string | null;
  url: string | null;
  filename: string | null;
  questions: StudentQuestion[];
  completed: boolean;
  nav: ItemNav;
}

export interface QuestionResult {
  questionId: string;
  correct: boolean;
  correctOptionIds: string[];
  feedback?: string | null;
}

export interface SubmitResult {
  score: number;
  results: QuestionResult[];
  progress: number;
  nextItemId: string | null;
  aiExplanationsEnabled: boolean;
}

export interface TopicMastery {
  topicId: string;
  title: string;
  mastery: number;
}
export interface CourseMastery {
  courseId: string;
  algorithm: string;
  overall: number;
  weakestTopicId: string | null;
  topics: TopicMastery[];
}
export interface NextItem {
  itemId: string | null;
  topicId: string | null;
  reason: string;
}
