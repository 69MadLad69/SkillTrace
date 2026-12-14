"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { uid } from "@/lib/utils";
import { MaterialInput } from "@/features/ai/components/material-input";
import { useGenerateCourse } from "@/features/ai/hooks";
import type { AICourse } from "@/features/ai/types";
import type { ContentTopic } from "../../content-types";

function toTopics(course: AICourse): ContentTopic[] {
  return course.topics.map((t) => ({
    id: uid("t"),
    title: t.title,
    items: [
      {
        id: uid("i"), type: "lesson",
        title: t.lesson.title || `${t.title}: теорія`,
        content: t.lesson.content, url: null, filename: null, questions: [],
      },
      {
        id: uid("i"), type: "quiz", title: `${t.title}: тест`,
        content: null, url: null, filename: null,
        questions: t.quiz.map((q) => ({
          id: uid("q"),
          type: q.type === "multiple" ? "multiple" : "single",
          stem: q.stem,
          options: q.options.map((o) => ({ id: uid("o"), text: o.text, isCorrect: o.isCorrect })),
          answer: null,
        })),
      },
    ],
  }));
}

export function AIGeneratePanel({ onInsert }: { onInsert: (topics: ContentTopic[]) => void }) {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [maxTopics, setMaxTopics] = useState(4);
  const gen = useGenerateCourse();

  const canGenerate = (text.trim().length >= 10 || !!file) && !gen.isPending;

  const generate = () => {
    gen.mutate(
      { text, file, maxTopics },
      {
        onSuccess: (course) => {
          onInsert(toTopics(course));
          setText(""); setFile(null); setOpen(false);
        },
      },
    );
  };

  if (!open) {
    return (
      <div className="rounded-2xl border border-dashed border-border p-4">
        <div className="flex items-center justify-between gap-3">
          <div>
            <div className="font-medium">Згенерувати теми з матеріалу (ШІ)</div>
            <div className="text-sm text-muted-foreground">
              Вставте текст або завантажте файл — ШІ створить теми з уроками й тестами.
            </div>
          </div>
          <Button variant="outline" size="sm" onClick={() => setOpen(true)}>Згенерувати</Button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4 rounded-2xl border border-border p-5">
      <div className="flex items-center justify-between">
        <h2 className="font-medium">Генерація з ШІ</h2>
        <Button variant="ghost" size="sm" onClick={() => setOpen(false)}>Згорнути</Button>
      </div>
      <MaterialInput text={text} onText={setText} file={file} onFile={setFile} />
      <div className="flex flex-wrap items-center gap-3">
        <label className="text-sm text-muted-foreground">Макс. тем:</label>
        <Input
          type="number" min={1} max={10} value={maxTopics}
          onChange={(e) => setMaxTopics(Math.max(1, Math.min(10, Number(e.target.value) || 1)))}
          className="w-20"
        />
        <Button className="ml-auto" onClick={generate} disabled={!canGenerate}>
          {gen.isPending ? "Генеруємо…" : "Згенерувати та додати"}
        </Button>
      </div>
      <p className="text-xs text-muted-foreground">
        Згенеровані теми додаються до змісту нижче — перегляньте та збережіть.
      </p>
      {gen.isError && <p className="text-sm text-destructive">Не вдалося згенерувати. Спробуйте ще раз.</p>}
    </div>
  );
}
