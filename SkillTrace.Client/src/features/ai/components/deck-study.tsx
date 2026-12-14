"use client";

import { useState } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { useDeck } from "../hooks";

export function DeckStudy({ deckId }: { deckId: string }) {
  const { data: deck, isLoading, isError } = useDeck(deckId);
  const [idx, setIdx] = useState(0);
  const [flipped, setFlipped] = useState(false);

  const go = (dir: -1 | 1) => {
    setFlipped(false);
    setIdx((i) => Math.min((deck?.cards.length ?? 1) - 1, Math.max(0, i + dir)));
  };

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-2xl px-4 py-10">
        <Link href="/flashcards" className="text-sm text-muted-foreground hover:text-foreground">
          ← До флеш-карток
        </Link>

        {isLoading ? (
          <Skeleton className="mt-6 h-80 rounded-2xl" />
        ) : isError || !deck ? (
          <p className="mt-6 text-muted-foreground">Колоду не знайдено.</p>
        ) : deck.cards.length === 0 ? (
          <p className="mt-6 text-muted-foreground">У колоді немає карток.</p>
        ) : (
          <>
            <h1 className="mt-4 text-2xl font-semibold tracking-tight">{deck.title}</h1>
            <div className="mt-2 flex items-center justify-between text-sm text-muted-foreground">
              <span>Картка {idx + 1} з {deck.cards.length}</span>
              <span>{deck.provider === "offline" ? "офлайн-режим" : "Claude"}</span>
            </div>
            <Progress value={((idx + 1) / deck.cards.length) * 100} className="mt-2" />

            <button
              onClick={() => setFlipped((f) => !f)}
              className="mt-6 flex min-h-[18rem] w-full flex-col items-center justify-center rounded-2xl border border-border bg-muted/30 p-8 text-center transition-colors hover:border-foreground/30"
            >
              <span className="text-xs uppercase tracking-wide text-muted-foreground">
                {flipped ? "Відповідь" : "Питання"}
              </span>
              <span className="mt-3 text-lg">
                {flipped ? deck.cards[idx].back : deck.cards[idx].front}
              </span>
              {!flipped && (
                <span className="mt-4 text-xs text-muted-foreground">Натисніть, щоб перевернути</span>
              )}
            </button>

            <div className="mt-6 flex items-center justify-between">
              <Button variant="outline" onClick={() => go(-1)} disabled={idx === 0}>
                ← Назад
              </Button>
              <Button variant="ghost" onClick={() => setFlipped((f) => !f)}>
                Перевернути
              </Button>
              <Button onClick={() => go(1)} disabled={idx === deck.cards.length - 1}>
                Далі →
              </Button>
            </div>
          </>
        )}
      </main>
    </div>
  );
}
