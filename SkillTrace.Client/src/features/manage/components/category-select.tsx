"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { COURSE_CATEGORIES } from "@/features/courses/constants";

export function CategorySelect({
  value,
  onChange,
}: {
  value: string;
  onChange: (category: string) => void;
}) {
  const isPreset = (COURSE_CATEGORIES as readonly string[]).includes(value);
  const [custom, setCustom] = useState(!isPreset && value !== "");

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap gap-2">
        {COURSE_CATEGORIES.map((c) => {
          const active = c === "Інше" ? custom : !custom && value === c;
          return (
            <button
              key={c}
              type="button"
              onClick={() => {
                if (c === "Інше") {
                  setCustom(true);
                  onChange("");
                } else {
                  setCustom(false);
                  onChange(c);
                }
              }}
              className={`rounded-full border px-3 py-1 text-sm transition-colors ${
                active
                  ? "border-foreground bg-secondary text-secondary-foreground"
                  : "border-border text-muted-foreground hover:border-foreground/40 hover:text-foreground"
              }`}
            >
              {c}
            </button>
          );
        })}
      </div>
      {custom && (
        <Input
          autoFocus
          placeholder="Ваша категорія"
          value={value}
          onChange={(e) => onChange(e.target.value)}
        />
      )}
    </div>
  );
}
