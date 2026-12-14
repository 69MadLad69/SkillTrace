"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { aiApi, type GenInput } from "./api";

export function useAIStatus() {
  return useQuery({ queryKey: ["ai", "status"], queryFn: aiApi.status, staleTime: Infinity });
}

export function useMyDecks() {
  return useQuery({ queryKey: ["ai", "decks"], queryFn: aiApi.myDecks });
}

export function useDeck(id: string) {
  return useQuery({ queryKey: ["ai", "deck", id], queryFn: () => aiApi.deck(id) });
}

export function useGenerateFlashcards() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: GenInput) => aiApi.flashcards(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["ai", "decks"] }),
  });
}

export function useDeleteDeck() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => aiApi.deleteDeck(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["ai", "decks"] }),
  });
}

export function useGenerateCourse() {
  return useMutation({ mutationFn: (input: GenInput) => aiApi.course(input) });
}

export function useExplain(courseId: string, questionId: string, chosen: string[], enabled: boolean) {
  return useQuery({
    queryKey: ["ai", "explain", courseId, questionId, chosen.slice().sort().join(",")],
    queryFn: () => aiApi.explain(courseId, questionId, chosen),
    enabled,
    staleTime: Infinity,
    retry: false,
  });
}
