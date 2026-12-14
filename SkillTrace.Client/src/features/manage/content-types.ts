export type QuestionType = "single" | "multiple" | "open";
export type ItemType = "lesson" | "quiz" | "file" | "video";

export interface QuizOption {
  id: string;
  text: string;
  isCorrect: boolean;
}

export interface Question {
  id: string;
  type: QuestionType;
  stem: string;
  options: QuizOption[];
  answer?: string | null;
}

export interface ContentItem {
  id: string;
  type: ItemType;
  title: string;
  content?: string | null;
  url?: string | null;
  filename?: string | null;
  questions: Question[];
}

export interface ContentTopic {
  id: string;
  title: string;
  items: ContentItem[];
}

export interface CourseContent {
  topics: ContentTopic[];
}
