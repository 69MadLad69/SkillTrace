import type { HistoryItem } from "../types";

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("uk-UA", { day: "numeric", month: "long" });
}

export function HistoryList({ items }: { items: HistoryItem[] }) {
  if (items.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
        Ще немає пройдених матеріалів.
      </p>
    );
  }
  return (
    <ul className="divide-y divide-border rounded-xl border border-border">
      {items.map((it) => (
        <li key={it.id} className="flex items-center justify-between gap-4 p-4">
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="text-xs text-muted-foreground">
                {it.kind === "quiz" ? "Тест" : "Урок"}
              </span>
              <span className="truncate font-medium">{it.title}</span>
            </div>
            <div className="truncate text-sm text-muted-foreground">{it.courseTitle}</div>
          </div>
          <div className="shrink-0 text-right">
            {it.score !== null && (
              <div className="font-medium tabular-nums text-emerald-600">{it.score}%</div>
            )}
            <div className="text-xs text-muted-foreground">{formatDate(it.completedAt)}</div>
          </div>
        </li>
      ))}
    </ul>
  );
}
