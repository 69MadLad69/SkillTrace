export interface AIStatus {
  provider: "offline" | "anthropic";
  model: string;
  maxInputTokens: number;
  maxOutputTokens: number;
}

export interface Flashcard {
  id: string;
  front: string;
  back: string;
}

export interface DeckSummary {
  id: string;
  title: string;
  sourceName: string | null;
  provider: string | null;
  cardCount: number;
  createdAt: string;
}

export interface Deck extends DeckSummary {
  cards: Flashcard[];
}

export interface AIOption {
  text: string;
  isCorrect: boolean;
}

export interface AIQuestion {
  stem: string;
  type: string;
  options: AIOption[];
  explanation: string | null;
}

export interface AILesson {
  title: string;
  content: string;
}

export interface AITopic {
  title: string;
  lesson: AILesson;
  quiz: AIQuestion[];
}

export interface AICourse {
  title: string;
  description: string;
  category: string;
  topics: AITopic[];
}

export interface Explanation {
  explanation: string;
  provider: string;
}
