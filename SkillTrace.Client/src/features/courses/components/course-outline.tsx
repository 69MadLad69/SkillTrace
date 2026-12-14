import Link from "next/link";
import { StatusIcon } from "@/components/ui/status-icon";
import type { CourseDetail } from "../types";

export function CourseOutline({ course }: { course: CourseDetail }) {
  return (
    <div className="space-y-6">
      {course.topics.map((topic, ti) => (
        <section key={topic.id} className="overflow-hidden rounded-xl border border-border">
          <div className="flex items-center justify-between gap-3 border-b border-border p-4">
            <h3 className="font-medium">
              <span className="text-muted-foreground">Тема {ti + 1}. </span>
              {topic.title}
            </h3>
            {topic.progress !== null && (
              <span className="shrink-0 text-xs tabular-nums text-muted-foreground">
                {topic.progress}%
              </span>
            )}
          </div>
          <ul className="divide-y divide-border">
            {topic.items.map((item) => {
              const row = (
                <div className="flex items-center gap-3 p-4">
                  <StatusIcon status={item.status} />
                  <div className="min-w-0">
                    <div className="truncate text-sm font-medium">{item.title}</div>
                    <div className="text-xs text-muted-foreground">
                      {item.kind === "quiz" ? "Тест" : "Урок"}
                    </div>
                  </div>
                </div>
              );
              return (
                <li key={item.id}>
                  {course.enrolled ? (
                    <Link
                      href={`/courses/${course.id}/learn/${item.id}`}
                      className="block transition-colors hover:bg-muted/50"
                    >
                      {row}
                    </Link>
                  ) : (
                    <div className="opacity-70">{row}</div>
                  )}
                </li>
              );
            })}
          </ul>
        </section>
      ))}
    </div>
  );
}
