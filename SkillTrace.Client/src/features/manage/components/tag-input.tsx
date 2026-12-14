"use client";

import { useEffect, useRef, useState } from "react";
import { manageApi } from "../api";

export function TagInput({
  value,
  onChange,
}: {
  value: string[];
  onChange: (tags: string[]) => void;
}) {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [open, setOpen] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    let active = true;
    manageApi.searchTags(query.trim()).then((tags) => {
      if (active) setSuggestions(tags.filter((t) => !value.includes(t)).slice(0, 20));
    });
    return () => {
      active = false;
    };
  }, [query, value]);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  const add = (tag: string) => {
    const t = tag.trim().toLowerCase();
    if (t && !value.includes(t)) onChange([...value, t]);
    setQuery("");
    inputRef.current?.focus();
  };
  const remove = (tag: string) => onChange(value.filter((t) => t !== tag));

  const canCreate =
    query.trim().length > 0 &&
    !suggestions.includes(query.trim().toLowerCase()) &&
    !value.includes(query.trim().toLowerCase());

  return (
    <div className="relative" ref={boxRef}>
      {value.length > 0 && (
        <div className="mb-2 flex flex-wrap gap-2">
          {value.map((t) => (
            <span
              key={t}
              className="inline-flex items-center gap-1 rounded-full bg-secondary px-2.5 py-1 text-xs font-medium text-secondary-foreground"
            >
              {t}
              <button
                type="button"
                onClick={() => remove(t)}
                className="text-muted-foreground hover:text-foreground"
                aria-label={`Прибрати тег ${t}`}
              >
                ×
              </button>
            </span>
          ))}
        </div>
      )}

      <input
        ref={inputRef}
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onFocus={() => setOpen(true)}
        onKeyDown={(e) => {
          if (e.key === "Enter") {
            e.preventDefault();
            if (query.trim()) add(query);
          }
        }}
        placeholder="Пошук або створення тегу…"
        className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
      />

      {open && (suggestions.length > 0 || canCreate) && (
        <div className="absolute left-0 right-0 top-full z-50 mt-1 rounded-lg border border-border bg-background p-3 shadow-lg">
          <div className="flex flex-wrap gap-2">
            {canCreate && (
              <button
                type="button"
                onClick={() => add(query)}
                className="rounded-full border border-emerald-500 px-3 py-1 text-xs font-medium text-emerald-600 transition-colors hover:bg-emerald-50 dark:hover:bg-emerald-950"
              >
                + створити «{query.trim().toLowerCase()}»
              </button>
            )}
            {suggestions.map((s) => (
              <button
                key={s}
                type="button"
                onClick={() => add(s)}
                className="rounded-full border border-border px-3 py-1 text-xs font-medium text-foreground transition-colors hover:border-foreground/40 hover:bg-muted"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
