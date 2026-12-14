import { cn } from "@/lib/utils";
import type { ItemStatus } from "@/features/courses/types";

export function StatusIcon({ status }: { status: ItemStatus }) {
  if (status === "completed") {
    return (
      <span
        className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-emerald-500 text-white"
        aria-label="Завершено"
      >
        <svg viewBox="0 0 20 20" className="h-3 w-3" fill="none" stroke="currentColor" strokeWidth="3">
          <path d="M4 10l4 4 8-8" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </span>
    );
  }
  if (status === "in_progress") {
    return (
      <span
        className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full border-2 border-emerald-500"
        aria-label="Поточне"
      >
        <span className="h-2 w-2 rounded-full bg-emerald-500" />
      </span>
    );
  }
  return <span className={cn("h-5 w-5 shrink-0 rounded-full border-2 border-border")} aria-label="Не розпочато" />;
}
