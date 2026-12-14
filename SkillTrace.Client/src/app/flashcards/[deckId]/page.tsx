"use client";

import { use } from "react";
import { DeckStudy } from "@/features/ai/components/deck-study";

export default function DeckPage({ params }: { params: Promise<{ deckId: string }> }) {
  const { deckId } = use(params);
  return <DeckStudy deckId={deckId} />;
}
