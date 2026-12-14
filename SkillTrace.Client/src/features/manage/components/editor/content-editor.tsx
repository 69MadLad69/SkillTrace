"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { ItemEditor } from "./item-editor";
import { AIGeneratePanel } from "./ai-generate-panel";
import { useCourseContent, useSaveContent } from "../../hooks";
import { uid } from "@/lib/utils";
import type { ContentItem, ContentTopic, CourseContent, ItemType } from "../../content-types";

function blankItem(type: ItemType): ContentItem {
  const base: ContentItem = { id: uid("i"), type, title: "", content: null, url: null, filename: null, questions: [] };
  if (type === "lesson") base.content = "";
  if (type === "quiz")
    base.questions = [
      { id: uid("q"), type: "single", stem: "", options: [
        { id: uid("o"), text: "", isCorrect: true },
        { id: uid("o"), text: "", isCorrect: false },
      ], answer: null },
    ];
  return base;
}

const ADD_BUTTONS: { type: ItemType; label: string }[] = [
  { type: "lesson", label: "+ Урок" },
  { type: "quiz", label: "+ Тест" },
  { type: "file", label: "+ Файл" },
  { type: "video", label: "+ Відео" },
];

export function ContentEditor({ courseId }: { courseId: string }) {
  const { data, isLoading, isError } = useCourseContent(courseId);
  const save = useSaveContent(courseId);

  const [topics, setTopics] = useState<ContentTopic[]>([]);
  const [loadedSnapshot, setLoadedSnapshot] = useState<string>("");

  useEffect(() => {
    if (data) {
      setTopics(data.topics);
      setLoadedSnapshot(JSON.stringify(data.topics));
    }
  }, [data]);

  const dirty = JSON.stringify(topics) !== loadedSnapshot;

  const addTopic = () => setTopics((t) => [...t, { id: uid("t"), title: "Нова тема", items: [] }]);
  const updateTopic = (id: string, patch: Partial<ContentTopic>) =>
    setTopics((t) => t.map((x) => (x.id === id ? { ...x, ...patch } : x)));
  const removeTopic = (id: string) => setTopics((t) => t.filter((x) => x.id !== id));
  const moveTopic = (idx: number, dir: -1 | 1) =>
    setTopics((t) => {
      const next = [...t];
      const j = idx + dir;
      if (j < 0 || j >= next.length) return t;
      [next[idx], next[j]] = [next[j], next[idx]];
      return next;
    });

  const addItem = (topicId: string, type: ItemType) =>
    setTopics((t) => t.map((x) => (x.id === topicId ? { ...x, items: [...x.items, blankItem(type)] } : x)));
  const updateItem = (topicId: string, itemId: string, patch: Partial<ContentItem>) =>
    setTopics((t) =>
      t.map((x) =>
        x.id === topicId ? { ...x, items: x.items.map((it) => (it.id === itemId ? { ...it, ...patch } : it)) } : x,
      ),
    );
  const removeItem = (topicId: string, itemId: string) =>
    setTopics((t) => t.map((x) => (x.id === topicId ? { ...x, items: x.items.filter((it) => it.id !== itemId) } : x)));
  const moveItem = (topicId: string, idx: number, dir: -1 | 1) =>
    setTopics((t) =>
      t.map((x) => {
        if (x.id !== topicId) return x;
        const items = [...x.items];
        const j = idx + dir;
        if (j < 0 || j >= items.length) return x;
        [items[idx], items[j]] = [items[j], items[idx]];
        return { ...x, items };
      }),
    );

  const onSave = () => {
    const payload: CourseContent = { topics };
    save.mutate(payload, { onSuccess: () => setLoadedSnapshot(JSON.stringify(topics)) });
  };

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-4 py-10">
        <Link href={`/my-courses/${courseId}`} className="text-sm text-muted-foreground hover:text-foreground">
          ← До керування курсом
        </Link>

        <div className="mt-4 flex items-center justify-between gap-4">
          <h1 className="text-3xl font-semibold tracking-tight">Редагування змісту</h1>
          <div className="flex items-center gap-3">
            {save.isSuccess && !dirty && <span className="text-sm text-emerald-600">Збережено</span>}
            {dirty && <span className="text-sm text-muted-foreground">Незбережені зміни</span>}
            <Button onClick={onSave} disabled={!dirty || save.isPending}>
              {save.isPending ? "Зберігаємо…" : "Зберегти"}
            </Button>
          </div>
        </div>

        {isLoading ? (
          <Skeleton className="mt-8 h-96 rounded-xl" />
        ) : isError ? (
          <p className="mt-8 text-muted-foreground">Не вдалося завантажити зміст курсу.</p>
        ) : (
          <div className="mt-8 space-y-6">
            <AIGeneratePanel onInsert={(gen) => setTopics((t) => [...t, ...gen])} />

            {topics.length === 0 && (
              <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
                У курсі ще немає тем. Додайте першу тему, щоб почати.
              </p>
            )}

            {topics.map((topic, ti) => (
              <section key={topic.id} className="space-y-4 rounded-2xl border border-border p-5">
                <div className="flex items-center gap-2">
                  <span className="shrink-0 text-sm text-muted-foreground">Тема {ti + 1}</span>
                  <Input
                    value={topic.title}
                    onChange={(e) => updateTopic(topic.id, { title: e.target.value })}
                    className="font-medium"
                  />
                  <Button variant="ghost" size="sm" onClick={() => moveTopic(ti, -1)} aria-label="Тему вгору">↑</Button>
                  <Button variant="ghost" size="sm" onClick={() => moveTopic(ti, 1)} aria-label="Тему вниз">↓</Button>
                  <Button variant="ghost" size="sm" className="text-destructive" onClick={() => removeTopic(topic.id)}>
                    Видалити
                  </Button>
                </div>

                <div className="space-y-3">
                  {topic.items.map((item, ii) => (
                    <ItemEditor
                      key={item.id}
                      item={item}
                      onChange={(patch) => updateItem(topic.id, item.id, patch)}
                      onRemove={() => removeItem(topic.id, item.id)}
                      onMoveUp={ii > 0 ? () => moveItem(topic.id, ii, -1) : undefined}
                      onMoveDown={ii < topic.items.length - 1 ? () => moveItem(topic.id, ii, 1) : undefined}
                    />
                  ))}
                </div>

                <div className="flex flex-wrap gap-2">
                  {ADD_BUTTONS.map((b) => (
                    <Button key={b.type} variant="outline" size="sm" onClick={() => addItem(topic.id, b.type)}>
                      {b.label}
                    </Button>
                  ))}
                </div>
              </section>
            ))}

            <Button variant="outline" onClick={addTopic}>+ Додати тему</Button>
          </div>
        )}
      </main>
    </div>
  );
}
