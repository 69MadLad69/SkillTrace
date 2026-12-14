"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { StatusIcon } from "@/components/ui/status-icon";
import { useCourse } from "@/features/courses/hooks";

export function ContentPanel({ courseId }: { courseId: string }) {
  const { data, isLoading } = useCourse(courseId);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">Тести, конспекти та інші матеріали курсу.</p>
        <Button asChild size="sm">
          <Link href={`/my-courses/${courseId}/edit`}>Редагувати зміст</Link>
        </Button>
      </div>

      {isLoading ? (
        <Skeleton className="h-64 rounded-xl" />
      ) : !data || data.topics.length === 0 ? (
        <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          У курсі ще немає матеріалів. Додайте перший урок або тест у редакторі.
        </p>
      ) : (
        <div className="space-y-4">
          {data.topics.map((topic, ti) => (
            <section key={topic.id} className="overflow-hidden rounded-xl border border-border">
              <div className="border-b border-border p-4 font-medium">
                <span className="text-muted-foreground">Тема {ti + 1}. </span>{topic.title}
              </div>
              <ul className="divide-y divide-border">
                {topic.items.map((item) => (
                  <li key={item.id} className="flex items-center gap-3 p-4">
                    <StatusIcon status={item.status} />
                    <div>
                      <div className="text-sm font-medium">{item.title}</div>
                      <div className="text-xs text-muted-foreground">{item.kind === "quiz" ? "Тест" : "Урок"}</div>
                    </div>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
