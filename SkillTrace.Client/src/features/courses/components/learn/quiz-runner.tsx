"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";
import { useSubmitQuiz } from "../../hooks";
import type { StudentItem, SubmitResult } from "../../learn-types";
import { useExplain } from "@/features/ai/hooks";

function AnswerExplanation({
  courseId,
  questionId,
  chosen,
}: {
  courseId: string;
  questionId: string;
  chosen: string[];
}) {
  const { data, isLoading, isError } = useExplain(courseId, questionId, chosen, true);
  return (
    <div className="mt-3 rounded-lg border border-amber-500/40 bg-amber-50 p-3 text-sm dark:bg-amber-950/30">
      <div className="mb-1 font-medium text-amber-700 dark:text-amber-400">Пояснення ШІ</div>
      {isLoading ? (
        <div className="h-4 w-2/3 animate-pulse rounded bg-amber-200/60" />
      ) : isError || !data ? (
        <span className="text-muted-foreground">Пояснення зараз недоступне.</span>
      ) : (
        <p className="whitespace-pre-line text-foreground/90">{data.explanation}</p>
      )}
    </div>
  );
}

export function QuizRunner({
  courseId,
  item,
  onDone,
}: {
  courseId: string;
  item: StudentItem;
  onDone: (nextItemId: string | null) => void;
}) {
  const submit = useSubmitQuiz(courseId, item.id);
  const [answers, setAnswers] = useState<Record<string, string[]>>({});
  const [result, setResult] = useState<SubmitResult | null>(null);

  const resultById = (qid: string) => result?.results.find((r) => r.questionId === qid);

  const setChoice = (qid: string, optionId: string, multiple: boolean) => {
    setAnswers((prev) => {
      if (multiple) {
        const cur = new Set(prev[qid] ?? []);
        if (cur.has(optionId)) cur.delete(optionId);
        else cur.add(optionId);
        return { ...prev, [qid]: [...cur] };
      }
      return { ...prev, [qid]: [optionId] };
    });
  };
  const setOpen = (qid: string, text: string) => setAnswers((p) => ({ ...p, [qid]: [text] }));

  const allAnswered = item.questions.every((q) => (answers[q.id]?.some((a) => a.trim())) ?? false);

  const onSubmit = async () => {
    const r = await submit.mutateAsync(answers);
    setResult(r);
  };

  return (
    <div className="space-y-6">
      {item.questions.map((q, qi) => {
        const res = resultById(q.id);
        const selected = new Set(answers[q.id] ?? []);
        return (
          <div key={q.id} className="space-y-3 rounded-xl border border-border p-5">
            <div className="flex items-start justify-between gap-3">
              <h3 className="font-medium">
                <span className="text-muted-foreground">{qi + 1}. </span>{q.stem}
              </h3>
              {res && (
                <span className={cn("shrink-0 text-sm font-medium", res.correct ? "text-emerald-600" : "text-destructive")}>
                  {res.correct ? "Правильно" : "Неправильно"}
                </span>
              )}
            </div>

            {q.type === "open" ? (
              <div className="space-y-1">
                <Textarea
                  rows={4}
                  maxLength={1000}
                  disabled={!!result}
                  placeholder="Ваша розгорнута відповідь…"
                  value={answers[q.id]?.[0] ?? ""}
                  onChange={(e) => setOpen(q.id, e.target.value)}
                />
                {!result && (
                  <div className="text-right text-xs text-muted-foreground tabular-nums">
                    {(answers[q.id]?.[0] ?? "").length}/1000
                  </div>
                )}
              </div>
            ) : (
              <div className="space-y-2">
                {q.options.map((o) => {
                  const chosen = selected.has(o.id);
                  const isCorrect = res?.correctOptionIds.includes(o.id);
                  return (
                    <label
                      key={o.id}
                      className={cn(
                        "flex items-center gap-3 rounded-lg border p-3 text-sm transition-colors",
                        result
                          ? isCorrect
                            ? "border-emerald-500 bg-emerald-50 dark:bg-emerald-950/40"
                            : chosen
                              ? "border-destructive bg-destructive/5"
                              : "border-border"
                          : chosen
                            ? "border-foreground"
                            : "border-border hover:border-foreground/30",
                        !result && "cursor-pointer",
                      )}
                    >
                      <input
                        type={q.type === "multiple" ? "checkbox" : "radio"}
                        name={q.id}
                        disabled={!!result}
                        checked={chosen}
                        onChange={() => setChoice(q.id, o.id, q.type === "multiple")}
                        className="h-4 w-4 accent-emerald-500"
                      />
                      <span>{o.text}</span>
                    </label>
                  );
                })}
              </div>
            )}

            {res?.feedback && q.type === "open" && (
              <div className={cn("mt-3 rounded-lg border p-3 text-sm",
                res.correct ? "border-emerald-500/40 bg-emerald-50 dark:bg-emerald-950/30"
                             : "border-amber-500/40 bg-amber-50 dark:bg-amber-950/30")}>
                <div className="mb-1 font-medium">Перевірка відповіді</div>
                <p className="whitespace-pre-line text-foreground/90">{res.feedback}</p>
              </div>
            )}

            {result?.aiExplanationsEnabled && res && !res.correct && q.type !== "open" && (
              <AnswerExplanation courseId={courseId} questionId={q.id} chosen={answers[q.id] ?? []} />
            )}
          </div>
        );
      })}

      {result ? (
        <div className="flex items-center justify-between rounded-xl border border-border bg-muted/30 p-5">
          <div>
            <div className="text-sm text-muted-foreground">Результат</div>
            <div className="text-2xl font-semibold tabular-nums text-emerald-600">{result.score}%</div>
          </div>
          <Button onClick={() => onDone(result.nextItemId)}>
            {result.nextItemId ? "Далі" : "До курсу"}
          </Button>
        </div>
      ) : (
        <Button onClick={onSubmit} disabled={!allAnswered || submit.isPending}>
          {submit.isPending ? "Перевіряємо…" : "Завершити тест"}
        </Button>
      )}
    </div>
  );
}
