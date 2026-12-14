"use client";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { QuizEditor } from "./quiz-editor";
import type { ContentItem } from "../../content-types";

const TYPE_LABEL: Record<ContentItem["type"], string> = {
  lesson: "Урок",
  quiz: "Тест",
  file: "Файл",
  video: "Відео",
};

export function ItemEditor({
  item,
  onChange,
  onRemove,
  onMoveUp,
  onMoveDown,
}: {
  item: ContentItem;
  onChange: (patch: Partial<ContentItem>) => void;
  onRemove: () => void;
  onMoveUp?: () => void;
  onMoveDown?: () => void;
}) {
  return (
    <div className="space-y-3 rounded-xl border border-border p-4">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Badge tone="neutral">{TYPE_LABEL[item.type]}</Badge>
        </div>
        <div className="flex items-center gap-1">
          {onMoveUp && <Button variant="ghost" size="sm" onClick={onMoveUp} aria-label="Вгору">↑</Button>}
          {onMoveDown && <Button variant="ghost" size="sm" onClick={onMoveDown} aria-label="Вниз">↓</Button>}
          <Button variant="ghost" size="sm" className="text-destructive" onClick={onRemove}>Видалити</Button>
        </div>
      </div>

      <div className="space-y-1">
        <Label>Назва</Label>
        <Input value={item.title} onChange={(e) => onChange({ title: e.target.value })} />
      </div>

      {item.type === "lesson" && (
        <div className="space-y-1">
          <Label>Матеріал</Label>
          <Textarea
            rows={5}
            placeholder="Текст уроку або конспект…"
            value={item.content ?? ""}
            onChange={(e) => onChange({ content: e.target.value })}
          />
        </div>
      )}

      {item.type === "video" && (
        <div className="space-y-1">
          <Label>Посилання</Label>
          <Input
            placeholder="https://…"
            value={item.url ?? ""}
            onChange={(e) => onChange({ url: e.target.value })}
          />
        </div>
      )}

      {item.type === "file" && (
        <div className="space-y-1">
          <Label>Файл (PDF / DOCX)</Label>
          <input
            type="file"
            accept=".pdf,.docx,.doc,.txt"
            onChange={(e) => onChange({ filename: e.target.files?.[0]?.name ?? item.filename })}
            className="block w-full text-sm text-muted-foreground file:mr-3 file:rounded-md file:border file:border-border file:bg-transparent file:px-3 file:py-1.5 file:text-sm"
          />
          {item.filename && <p className="text-xs text-muted-foreground">Поточний файл: {item.filename}</p>}
          <p className="text-xs text-muted-foreground">
            У демо зберігається лише назва файлу; справжнє завантаження додамо з AI-функцією flashcards.
          </p>
        </div>
      )}

      {item.type === "quiz" && (
        <div className="space-y-2">
          <Label>Питання</Label>
          <QuizEditor questions={item.questions} onChange={(questions) => onChange({ questions })} />
        </div>
      )}
    </div>
  );
}
