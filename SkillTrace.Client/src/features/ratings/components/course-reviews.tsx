"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { Stars } from "@/components/ui/stars";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/lib/auth/auth-context";
import { useReviews, useRate } from "../hooks";

function StarPicker({ value, onChange }: { value: number; onChange: (v: number) => void }) {
  const [hover, setHover] = useState(0);
  const shown = hover || value;
  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((n) => (
        <button
          key={n}
          type="button"
          onMouseEnter={() => setHover(n)}
          onMouseLeave={() => setHover(0)}
          onClick={() => onChange(n)}
          aria-label={`${n} з 5`}
          className="p-0.5"
        >
          <svg viewBox="0 0 20 20" className="h-6 w-6 text-amber-500" fill={n <= shown ? "currentColor" : "none"}
               stroke="currentColor" strokeWidth="1.5">
            <path strokeLinejoin="round" d="M10 2.5l2.2 4.6 5 .7-3.6 3.5.9 5-4.5-2.4-4.5 2.4.9-5L2.8 7.8l5-.7L10 2.5z" />
          </svg>
        </button>
      ))}
    </div>
  );
}

function fmtDate(iso: string) {
  return iso ? new Date(iso).toLocaleDateString("uk-UA", { day: "numeric", month: "long", year: "numeric" }) : "";
}

export function CourseReviews({ courseId }: { courseId: string }) {
  const { status } = useAuth();
  const authed = status === "authenticated";
  const { data, isLoading } = useReviews(courseId);
  const rate = useRate(courseId);

  const [editing, setEditing] = useState(false);
  const [stars, setStars] = useState(0);
  const [comment, setComment] = useState("");

  useEffect(() => {
    if (editing && data?.myRating) {
      setStars(data.myRating.stars);
      setComment(data.myRating.comment);
    } else if (editing && !data?.myRating) {
      setStars(0);
      setComment("");
    }
  }, [editing, data?.myRating]);

  const submit = () => {
    if (stars < 1) return;
    rate.mutate({ stars, comment: comment.trim() }, { onSuccess: () => setEditing(false) });
  };

  return (
    <section className="space-y-5">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-lg font-semibold tracking-tight">Відгуки</h2>
        {isLoading ? null : <Stars value={data?.average ?? 0} count={data?.count ?? 0} />}
      </div>

      {authed && (
        !editing ? (
          <Button variant="outline" size="sm" onClick={() => setEditing(true)}>
            {data?.myRating ? "Змінити мою оцінку" : "Оцінити курс"}
          </Button>
        ) : (
          <div className="space-y-3 rounded-xl border border-border p-4">
            <div className="flex items-center gap-3">
              <span className="text-sm text-muted-foreground">Ваша оцінка:</span>
              <StarPicker value={stars} onChange={setStars} />
            </div>
            <Textarea
              rows={3}
              placeholder="Відгук (необовʼязково)…"
              value={comment}
              onChange={(e) => setComment(e.target.value)}
            />
            <div className="flex items-center gap-2">
              <Button size="sm" onClick={submit} disabled={stars < 1 || rate.isPending}>
                {rate.isPending ? "Зберігаємо…" : "Зберегти"}
              </Button>
              <Button variant="ghost" size="sm" onClick={() => setEditing(false)}>Скасувати</Button>
              {data?.myRating && (
                <span className="text-xs text-muted-foreground">
                  Ви вже оцінили на момент {data.myRating.progressAtReview}% проходження.
                </span>
              )}
            </div>
          </div>
        )
      )}

      {isLoading ? (
        <Skeleton className="h-32 rounded-xl" />
      ) : !data || data.reviews.length === 0 ? (
        <p className="rounded-xl border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
          Ще немає відгуків. Станьте першим!
        </p>
      ) : (
        <ul className="space-y-3">
          {data.reviews.map((r) => (
            <li key={r.id} className="rounded-xl border border-border p-4">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium">{r.authorName}</span>
                <Stars value={r.stars} />
              </div>
              <div className="mt-1 flex items-center gap-2">
                <Badge tone="muted">пройдено {r.progressAtReview}%</Badge>
                <span className="text-xs text-muted-foreground">{fmtDate(r.createdAt)}</span>
              </div>
              {r.comment && <p className="mt-2 text-sm text-foreground/90">{r.comment}</p>}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
