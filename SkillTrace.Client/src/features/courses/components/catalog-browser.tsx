"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Input } from "@/components/ui/input";
import { ShowMore, SortSelect, type SortKey } from "@/components/ui/filter-bar";
import { SuggestPicker } from "@/components/ui/suggest-picker";
import { Skeleton } from "@/components/ui/skeleton";
import { CourseCard } from "./course-card";
import { useCategories, useAllTags } from "../hooks";
import { coursesApi } from "../api";
import type { Course } from "../types";

const PAGE = 9;

export function CatalogBrowser() {
  const { data: categories } = useCategories();
  const { data: allTags } = useAllTags();
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [tag, setTag] = useState("");
  const [sort, setSort] = useState<SortKey>("newest");
  const [items, setItems] = useState<Course[]>([]);
  const [offset, setOffset] = useState(0);
  const [done, setDone] = useState(false);
  const [loading, setLoading] = useState(false);
  const reqId = useRef(0);

  const load = useCallback(
    async (reset: boolean, off: number) => {
      const id = ++reqId.current;
      setLoading(true);
      try {
        const page = await coursesApi.search({
          q: query.trim(), category: category.trim(), tags: tag.trim(), sort,
          limit: PAGE, offset: reset ? 0 : off,
        });
        if (id !== reqId.current) return;
        setItems((prev) => (reset ? page : [...prev, ...page]));
        setOffset((reset ? 0 : off) + page.length);
        setDone(page.length < PAGE);
      } finally {
        if (id === reqId.current) setLoading(false);
      }
    },
    [query, category, tag, sort],
  );

  useEffect(() => {
    const t = setTimeout(() => load(true, 0), 300);
    return () => clearTimeout(t);
  }, [query, category, tag, sort, load]);

  return (
    <section className="space-y-5">
      <h2 className="text-lg font-semibold tracking-tight">Каталог курсів</h2>
      <div className="flex flex-wrap items-center gap-3">
        <Input
          placeholder="Пошук курсів за назвою…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="max-w-xs"
        />
        <SuggestPicker value={category} onChange={setCategory} options={categories ?? []}
                       placeholder="Категорія" className="w-44" />
        <SuggestPicker value={tag} onChange={setTag} options={allTags ?? []}
                       placeholder="Тег" className="w-40" />
        <SortSelect value={sort} onChange={setSort} />
      </div>

      {loading && items.length === 0 ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-40 rounded-xl" />)}
        </div>
      ) : items.length === 0 ? (
        <p className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          Нічого не знайдено. Спробуйте інший запит, категорію чи тег.
        </p>
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {items.map((c) => <CourseCard key={c.id} course={c} />)}
          </div>
          {!done && <ShowMore onClick={() => load(false, offset)} />}
        </>
      )}
    </section>
  );
}
