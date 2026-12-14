"use client";

import { useRef } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { useAIStatus } from "../hooks";

export function MaterialInput({
  text,
  onText,
  file,
  onFile,
  rows = 6,
}: {
  text: string;
  onText: (v: string) => void;
  file: File | null;
  onFile: (f: File | null) => void;
  rows?: number;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const { data: status } = useAIStatus();

  return (
    <div className="space-y-3">
      <Textarea
        rows={rows}
        placeholder="Вставте навчальний матеріал сюди…"
        value={text}
        onChange={(e) => onText(e.target.value)}
        disabled={!!file}
      />
      <div className="flex flex-wrap items-center gap-3">
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,.txt,.md"
          className="hidden"
          onChange={(e) => onFile(e.target.files?.[0] ?? null)}
        />
        {file ? (
          <div className="flex items-center gap-2 text-sm">
            <Badge tone="muted">{file.name}</Badge>
            <Button variant="ghost" size="sm" onClick={() => onFile(null)}>Прибрати</Button>
          </div>
        ) : (
          <Button variant="outline" size="sm" onClick={() => inputRef.current?.click()}>
            Завантажити файл (PDF/DOCX/TXT)
          </Button>
        )}
        <span className="ml-auto text-xs text-muted-foreground">
          {status
            ? status.provider === "anthropic"
              ? `ШІ: Claude (${status.model})`
              : "ШІ: офлайн-режим (без ключа)"
            : ""}
        </span>
      </div>
    </div>
  );
}
