"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { uid } from "@/lib/utils";
import type { Question, QuestionType } from "../../content-types";

const TYPE_LABELS: Record<QuestionType, string> = {
  single: "Одна правильна",
  multiple: "Кілька правильних",
  open: "Відкрита відповідь",
};

export function QuizEditor({
  questions,
  onChange,
}: {
  questions: Question[];
  onChange: (q: Question[]) => void;
}) {
  const update = (id: string, patch: Partial<Question>) =>
    onChange(questions.map((q) => (q.id === id ? { ...q, ...patch } : q)));

  const addQuestion = () =>
    onChange([
      ...questions,
      { id: uid("q"), type: "single", stem: "", options: [
        { id: uid("o"), text: "", isCorrect: true },
        { id: uid("o"), text: "", isCorrect: false },
      ], answer: null },
    ]);

  const removeQuestion = (id: string) => onChange(questions.filter((q) => q.id !== id));

  const changeType = (q: Question, type: QuestionType) => {
    if (type === "open") {
      update(q.id, { type, options: [] });
    } else {
      const opts = q.options.length ? q.options : [
        { id: uid("o"), text: "", isCorrect: true },
        { id: uid("o"), text: "", isCorrect: false },
      ];

      if (type === "single" && !opts.some((o) => o.isCorrect)) opts[0].isCorrect = true;
      update(q.id, { type, options: opts });
    }
  };

  return (
    <div className="space-y-4">
      {questions.map((q, qi) => (
        <div key={q.id} className="space-y-3 rounded-lg border border-border p-4">
          <div className="flex items-center justify-between gap-3">
            <span className="text-sm font-medium">Питання {qi + 1}</span>
            <div className="flex items-center gap-2">
              <select
                value={q.type}
                onChange={(e) => changeType(q, e.target.value as QuestionType)}
                className="h-8 rounded-md border border-input bg-transparent px-2 text-sm"
              >
                {(["single", "multiple", "open"] as QuestionType[]).map((t) => (
                  <option key={t} value={t}>{TYPE_LABELS[t]}</option>
                ))}
              </select>
              <Button variant="ghost" size="sm" className="text-destructive" onClick={() => removeQuestion(q.id)}>
                Видалити
              </Button>
            </div>
          </div>

          <Input
            placeholder="Текст питання"
            value={q.stem}
            onChange={(e) => update(q.id, { stem: e.target.value })}
          />

          {q.type === "open" ? (
            <div className="space-y-1">
              <Label className="text-xs text-muted-foreground">Очікувана відповідь (необовʼязково)</Label>
              <Input
                placeholder="Зразок відповіді"
                value={q.answer ?? ""}
                onChange={(e) => update(q.id, { answer: e.target.value })}
              />
            </div>
          ) : (
            <OptionsEditor question={q} onChange={(opts) => update(q.id, { options: opts })} />
          )}
        </div>
      ))}

      <Button variant="outline" size="sm" onClick={addQuestion}>+ Додати питання</Button>
    </div>
  );
}

function OptionsEditor({
  question,
  onChange,
}: {
  question: Question;
  onChange: (opts: Question["options"]) => void;
}) {
  const { options, type } = question;

  const setCorrect = (id: string) => {
    if (type === "single") {
      onChange(options.map((o) => ({ ...o, isCorrect: o.id === id })));
    } else {
      onChange(options.map((o) => (o.id === id ? { ...o, isCorrect: !o.isCorrect } : o)));
    }
  };
  const setText = (id: string, text: string) =>
    onChange(options.map((o) => (o.id === id ? { ...o, text } : o)));
  const addOption = () => onChange([...options, { id: uid("o"), text: "", isCorrect: false }]);
  const removeOption = (id: string) => onChange(options.filter((o) => o.id !== id));

  return (
    <div className="space-y-2">
      {options.map((o) => (
        <div key={o.id} className="flex items-center gap-2">
          <input
            type={type === "single" ? "radio" : "checkbox"}
            checked={o.isCorrect}
            onChange={() => setCorrect(o.id)}
            aria-label="Правильний варіант"
            className="h-4 w-4 accent-emerald-500"
          />
          <Input
            placeholder="Варіант відповіді"
            value={o.text}
            onChange={(e) => setText(o.id, e.target.value)}
          />
          {options.length > 2 && (
            <button
              type="button"
              onClick={() => removeOption(o.id)}
              className="shrink-0 text-muted-foreground hover:text-destructive"
              aria-label="Прибрати варіант"
            >
              ×
            </button>
          )}
        </div>
      ))}
      <Button variant="ghost" size="sm" onClick={addOption}>+ Варіант</Button>
      <p className="text-xs text-muted-foreground">
        {type === "single" ? "Позначте один правильний варіант." : "Позначте всі правильні варіанти."}
      </p>
    </div>
  );
}
