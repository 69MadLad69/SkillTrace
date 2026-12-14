"use client";

import type { ReactNode } from "react";
import { Input } from "./input";
import { Button } from "./button";

const selectCls =
  "rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-foreground";

export function FilterBar({
  query,
  onQuery,
  placeholder = "Пошук…",
  category,
  onCategory,
  categories,
  right,
}: {
  query: string;
  onQuery: (v: string) => void;
  placeholder?: string;
  category?: string;
  onCategory?: (v: string) => void;
  categories?: string[];
  right?: ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-center gap-3">
      <Input
        placeholder={placeholder}
        value={query}
        onChange={(e) => onQuery(e.target.value)}
        className="max-w-xs"
      />
      {categories && onCategory && (
        <select className={selectCls} value={category ?? ""} onChange={(e) => onCategory(e.target.value)}>
          <option value="">Усі категорії</option>
          {categories.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      )}
      {right}
    </div>
  );
}

export function ShowMore({
  onClick,
  remaining,
  step,
}: {
  onClick: () => void;
  remaining?: number;
  step?: number;
}) {
  if (remaining !== undefined && remaining <= 0) return null;
  let label = "Показати ще";
  if (remaining !== undefined) {
    const next = step ? Math.min(step, remaining) : remaining;
    label = `Показати ще (${next})`;
  }
  return (
    <div className="flex justify-center pt-2">
      <Button variant="outline" size="sm" onClick={onClick}>
        {label}
      </Button>
    </div>
  );
}

export type SortKey = "newest" | "oldest" | "title";

const SORT_SELECT =
  "rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-foreground";

export function SortSelect({ value, onChange }: { value: SortKey; onChange: (v: SortKey) => void }) {
  return (
    <select className={SORT_SELECT} value={value} onChange={(e) => onChange(e.target.value as SortKey)}>
      <option value="newest">Спочатку нові</option>
      <option value="oldest">Спочатку старі</option>
      <option value="title">За назвою</option>
    </select>
  );
}

export function sortItems<T extends { createdAt?: string; title?: string }>(items: T[], key: SortKey): T[] {
  const out = [...items];
  if (key === "title") out.sort((a, b) => (a.title ?? "").localeCompare(b.title ?? "", "uk"));
  else if (key === "oldest") out.sort((a, b) => (a.createdAt ?? "").localeCompare(b.createdAt ?? ""));
  else out.sort((a, b) => (b.createdAt ?? "").localeCompare(a.createdAt ?? ""));
  return out;
}
