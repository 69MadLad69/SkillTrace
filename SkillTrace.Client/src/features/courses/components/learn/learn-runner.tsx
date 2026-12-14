"use client";

import { useRouter } from "next/navigation";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { QuizRunner } from "./quiz-runner";
import { useLearnItem, useCompleteItem } from "../../hooks";

export function LearnRunner({ courseId, itemId }: { courseId: string; itemId: string }) {
  const router = useRouter();
  const { data: item, isLoading, isError } = useLearnItem(courseId, itemId);
  const complete = useCompleteItem(courseId);

  const goTo = (nextItemId: string | null) =>
    router.push(nextItemId ? `/courses/${courseId}/learn/${nextItemId}` : `/courses/${courseId}`);

  const finishNonQuiz = async () => {
    const r = await complete.mutateAsync(itemId);
    goTo(r.nextItemId);
  };

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-4 py-10">
        <Link href={`/courses/${courseId}`} className="text-sm text-muted-foreground hover:text-foreground">
          ← До курсу
        </Link>

        {isLoading ? (
          <Skeleton className="mt-6 h-96 rounded-xl" />
        ) : isError || !item ? (
          <p className="mt-6 text-muted-foreground">Не вдалося завантажити матеріал.</p>
        ) : (
          <>
            <div className="mt-4 space-y-3">
              <div className="flex items-center justify-between text-sm text-muted-foreground">
                <span>{item.nav.topicTitle}</span>
                <span className="tabular-nums">{item.nav.index} / {item.nav.total}</span>
              </div>
              <Progress value={(item.nav.index / item.nav.total) * 100} />
              <h1 className="text-2xl font-semibold tracking-tight">{item.title}</h1>
            </div>

            <div className="mt-8">
              {item.type === "lesson" && (
                <article className="whitespace-pre-wrap text-[15px] leading-7 text-foreground/90">
                  {item.content || "У цьому уроці поки немає тексту."}
                </article>
              )}

              {item.type === "video" && (
                <div className="space-y-3">
                  <p className="text-muted-foreground">Відеоматеріал:</p>
                  {item.url ? (
                    <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-emerald-600 underline underline-offset-4">
                      Відкрити відео
                    </a>
                  ) : (
                    <p className="text-sm text-muted-foreground">Посилання не додано.</p>
                  )}
                </div>
              )}

              {item.type === "file" && (
                <div className="space-y-2 rounded-xl border border-border p-5">
                  <p className="font-medium">{item.filename ?? "Файл"}</p>
                  <p className="text-sm text-muted-foreground">
                    Матеріал для завантаження. У демо доступна лише назва файлу.
                  </p>
                </div>
              )}

              {item.type === "quiz" && (
                <QuizRunner courseId={courseId} item={item} onDone={goTo} />
              )}
            </div>

            {item.type !== "quiz" && (
              <div className="mt-8 flex items-center justify-between">
                {item.nav.prevItemId ? (
                  <Button variant="outline" onClick={() => goTo(item.nav.prevItemId)}>Назад</Button>
                ) : <span />}
                <Button onClick={finishNonQuiz} disabled={complete.isPending}>
                  {complete.isPending ? "Зберігаємо…" : item.nav.nextItemId ? "Завершити та далі" : "Завершити курс"}
                </Button>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
