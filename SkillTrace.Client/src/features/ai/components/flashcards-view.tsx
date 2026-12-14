"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { SiteHeader } from "@/components/layout/site-header";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { FilterBar, ShowMore, SortSelect, sortItems, type SortKey } from "@/components/ui/filter-bar";
import { MaterialInput } from "./material-input";
import { useGenerateFlashcards, useMyDecks, useDeleteDeck } from "../hooks";

const PAGE = 6;

export function FlashcardsView() {
  const router = useRouter();
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [count, setCount] = useState(10);
  const gen = useGenerateFlashcards();
  const decks = useMyDecks();
  const del = useDeleteDeck();

  const [deckQuery, setDeckQuery] = useState("");
  const [deckSort, setDeckSort] = useState<SortKey>("newest");
  const [shown, setShown] = useState(PAGE);
  const filteredDecks = useMemo(() => {
    const s = deckQuery.trim().toLowerCase();
    const matched = (decks.data ?? []).filter(
      (d) => !s || d.title.toLowerCase().includes(s) || (d.sourceName ?? "").toLowerCase().includes(s),
    );
    return sortItems(matched, deckSort);
  }, [decks.data, deckQuery, deckSort]);

  const canGenerate = (text.trim().length >= 10 || !!file) && !gen.isPending;

  const onGenerate = () => {
    gen.mutate(
      { text, file, count },
      { onSuccess: (deck) => router.push(`/flashcards/${deck.id}`) },
    );
  };

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-4 py-10">
        <h1 className="text-3xl font-semibold tracking-tight">Флеш-картки</h1>
        <p className="mt-1 text-muted-foreground">
          Згенеруйте картки з вашого матеріалу — вставте текст або завантажте файл.
        </p>

        <section className="mt-6 space-y-4 rounded-2xl border border-border p-5">
          <MaterialInput text={text} onText={setText} file={file} onFile={setFile} />
          <div className="flex flex-wrap items-center gap-3">
            <label className="text-sm text-muted-foreground">Карток:</label>
            <Input
              type="number"
              min={1}
              max={50}
              value={count}
              onChange={(e) => setCount(Math.max(1, Math.min(50, Number(e.target.value) || 1)))}
              className="w-20"
            />
            <Button className="ml-auto" onClick={onGenerate} disabled={!canGenerate}>
              {gen.isPending ? "Генеруємо…" : "Згенерувати картки"}
            </Button>
          </div>
          {gen.isError && (
            <p className="text-sm text-destructive">
              Не вдалося згенерувати. Перевірте матеріал або файл і спробуйте ще раз.
            </p>
          )}
        </section>

        <section className="mt-10 space-y-3">
          <h2 className="font-medium">Мої колоди</h2>
          {decks.isLoading ? (
            <Skeleton className="h-40 rounded-xl" />
          ) : !decks.data || decks.data.length === 0 ? (
            <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
              Ще немає колод. Згенеруйте першу вище.
            </p>
          ) : (
            <>
            <FilterBar query={deckQuery} onQuery={setDeckQuery} placeholder="Пошук колод…"
                       right={<SortSelect value={deckSort} onChange={setDeckSort} />} />
            {filteredDecks.length === 0 ? (
              <p className="rounded-xl border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
                Нічого не знайдено.
              </p>
            ) : (
            <ul className="divide-y divide-border rounded-xl border border-border">
              {filteredDecks.slice(0, shown).map((d) => (
                <li key={d.id} className="flex items-center justify-between gap-3 p-4">
                  <Link href={`/flashcards/${d.id}`} className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <span className="truncate font-medium">{d.title}</span>
                      <Badge tone="muted">{d.cardCount} карток</Badge>
                      {d.provider === "offline" && <Badge tone="muted">офлайн</Badge>}
                    </div>
                    <div className="truncate text-xs text-muted-foreground">
                      {d.sourceName ?? "текст"} · {new Date(d.createdAt).toLocaleDateString("uk-UA")}
                    </div>
                  </Link>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-destructive"
                    onClick={() => del.mutate(d.id)}
                    disabled={del.isPending}
                  >
                    Видалити
                  </Button>
                </li>
              ))}
            </ul>
            )}
            <ShowMore onClick={() => setShown((n) => n + PAGE)} remaining={filteredDecks.length - shown} step={PAGE} />
            </>
          )}
        </section>
      </main>
    </div>
  );
}
