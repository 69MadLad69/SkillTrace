"use client";

import { useEffect, useRef, useState } from "react";

export function SuggestPicker({
  value,
  onChange,
  options,
  placeholder = "Оберіть…",
  className = "",
}: {
  value: string;
  onChange: (v: string) => void;
  options: string[];
  placeholder?: string;
  className?: string;
}) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  const q = query.trim().toLowerCase();
  const matches = options.filter((o) => o.toLowerCase().includes(q)).slice(0, 30);

  const pick = (v: string) => {
    onChange(v);
    setQuery("");
    setOpen(false);
  };
  const clear = () => {
    onChange("");
    setQuery("");
    inputRef.current?.focus();
  };

  return (
    <div className={`relative ${className}`} ref={boxRef}>
      {value ? (
        <div className="flex h-9 items-center gap-1 rounded-md border border-input bg-transparent px-2 text-sm">
          <span className="truncate">{value}</span>
          <button
            type="button"
            onClick={clear}
            className="ml-auto shrink-0 text-muted-foreground hover:text-foreground"
            aria-label="Очистити"
          >
            ×
          </button>
        </div>
      ) : (
        <input
          ref={inputRef}
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          placeholder={placeholder}
          className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        />
      )}

      {open && !value && matches.length > 0 && (
        <div className="absolute left-0 right-0 top-full z-50 mt-1 max-h-60 overflow-auto rounded-lg border border-border bg-background p-3 shadow-lg">
          <div className="flex flex-wrap gap-2">
            {matches.map((o) => (
              <button
                key={o}
                type="button"
                onClick={() => pick(o)}
                className="rounded-full border border-border px-3 py-1 text-xs font-medium text-foreground transition-colors hover:border-foreground/40 hover:bg-muted"
              >
                {o}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
