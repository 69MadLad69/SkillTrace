"use client";

import { useMemo, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Stars } from "@/components/ui/stars";
import { Skeleton } from "@/components/ui/skeleton";
import { FilterBar, ShowMore } from "@/components/ui/filter-bar";
import { useReviews } from "@/features/ratings/hooks";

const PAGE = 8;
const STAR_FILTERS = [
  { v: 0, label: "Усі" },
  { v: 5, label: "5★" },
  { v: 4, label: "4★" },
  { v: 3, label: "3★" },
  { v: 2, label: "≤2★" },
];

function fmt(iso: string) {
  return iso ? new Date(iso).toLocaleDateString("uk-UA", { day: "numeric", month: "long", year: "numeric" }) : "";
}

export function ReviewsPanel({ courseId }: { courseId: string }) {
  const { data, isLoading } = useReviews(courseId);
  const [query, setQuery] = useState("");
  const [stars, setStars] = useState(0);
  const [shown, setShown] = useState(PAGE);

  const filtered = useMemo(() => {
    const s = query.trim().toLowerCase();
    return (data?.reviews ?? []).filter((r) => {
      if (stars === 2 ? r.stars > 2 : stars && r.stars !== stars) return false;
      return !s || r.authorName.toLowerCase().includes(s) || r.comment.toLowerCase().includes(s);
    });
  }, [data?.reviews, query, stars]);

  if (isLoading) return <Skeleton className="h-64 rounded-xl" />;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-3">
        <div className="text-sm text-muted-foreground">
          Середня оцінка курсу
        </div>
        <Stars value={data?.average ?? 0} count={data?.count ?? 0} />
      </div>

      <FilterBar
        query={query}
        onQuery={setQuery}
        placeholder="Пошук за автором або текстом…"
        right={
          <div className="flex flex-wrap gap-1.5">
            {STAR_FILTERS.map((f) => (
              <button
                key={f.v}
                onClick={() => setStars(f.v)}
                className={`rounded-full px-3 py-1 text-sm transition-colors ${
                  stars === f.v ? "bg-secondary text-secondary-foreground" : "text-muted-foreground hover:text-foreground"
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>
        }
      />

      {(data?.reviews.length ?? 0) === 0 ? (
        <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          Ще немає відгуків на цей курс.
        </p>
      ) : filtered.length === 0 ? (
        <p className="rounded-xl border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
          Немає відгуків за цим фільтром.
        </p>
      ) : (
        <>
          <ul className="space-y-3">
            {filtered.slice(0, shown).map((r) => (
              <li key={r.id} className="rounded-xl border border-border p-4">
                <div className="flex items-center justify-between gap-3">
                  <span className="font-medium">{r.authorName}</span>
                  <Stars value={r.stars} />
                </div>
                <div className="mt-1 flex items-center gap-2">
                  <Badge tone="muted">пройдено {r.progressAtReview}%</Badge>
                  <span className="text-xs text-muted-foreground">{fmt(r.createdAt)}</span>
                </div>
                {r.comment && <p className="mt-2 text-sm text-foreground/90">{r.comment}</p>}
              </li>
            ))}
          </ul>
          <ShowMore onClick={() => setShown((n) => n + PAGE)} remaining={filtered.length - shown} step={PAGE} />
        </>
      )}
    </div>
  );
}
