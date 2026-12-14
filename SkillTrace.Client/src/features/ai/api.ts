import { api } from "@/lib/api/client";
import type {
  AICourse,
  AILesson,
  AIQuestion,
  AIStatus,
  Deck,
  DeckSummary,
  Explanation,
} from "./types";

const FORM = { headers: { "Content-Type": undefined } } as const;

export interface GenInput {
  text?: string;
  file?: File | null;
  count?: number;
  language?: string;
  maxTopics?: number;
}

function form(input: GenInput): FormData {
  const fd = new FormData();
  if (input.text) fd.append("text", input.text);
  if (input.file) fd.append("file", input.file);
  if (input.count != null) fd.append("count", String(input.count));
  if (input.maxTopics != null) fd.append("maxTopics", String(input.maxTopics));
  fd.append("language", input.language ?? "uk");
  return fd;
}

export const aiApi = {
  status: () => api.get<AIStatus>("/ai/status").then((r) => r.data),

  flashcards: (input: GenInput) =>
    api.post<Deck>("/ai/flashcards", form(input), FORM).then((r) => r.data),
  quiz: (input: GenInput) =>
    api.post<AIQuestion[]>("/ai/quiz", form(input), FORM).then((r) => r.data),
  lesson: (input: GenInput) =>
    api.post<AILesson>("/ai/lesson", form(input), FORM).then((r) => r.data),
  course: (input: GenInput) =>
    api.post<AICourse>("/ai/course", form(input), FORM).then((r) => r.data),

  myDecks: () => api.get<DeckSummary[]>("/me/decks").then((r) => r.data),
  deck: (id: string) => api.get<Deck>(`/decks/${id}`).then((r) => r.data),
  deleteDeck: (id: string) => api.delete(`/decks/${id}`).then((r) => r.data),

  explain: (courseId: string, questionId: string, chosen: string[]) =>
    api
      .post<Explanation>(`/courses/${courseId}/questions/${questionId}/explain`, { chosen })
      .then((r) => r.data),
};
