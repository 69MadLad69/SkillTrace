import Link from "next/link";
import { Progress } from "@/components/ui/progress";
import type { EnrolledCourse } from "@/features/courses/types";

export function ProgressList({ courses }: { courses: EnrolledCourse[] }) {
  if (courses.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
        Ви ще не почали жодного курсу.
      </p>
    );
  }
  return (
    <ul className="space-y-5">
      {courses.map((c) => (
        <li key={c.id}>
          <div className="flex items-center justify-between gap-2 text-sm">
            <Link href={`/courses/${c.id}`} className="font-medium hover:underline">
              {c.title}
            </Link>
            <span className="tabular-nums text-muted-foreground">{c.progress}%</span>
          </div>
          <Progress value={c.progress} className="mt-2" />
          <p className="mt-1 text-xs text-muted-foreground">Рекомендована тема: {c.nextTopic}</p>
        </li>
      ))}
    </ul>
  );
}
