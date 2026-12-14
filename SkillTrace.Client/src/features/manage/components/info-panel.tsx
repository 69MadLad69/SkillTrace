"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Stars } from "@/components/ui/stars";
import { TagInput } from "./tag-input";
import { CategorySelect } from "./category-select";
import { AlgorithmSelector } from "./algorithm-selector";
import { useInvite, useUpdateCourse, useDeleteCourse } from "../hooks";
import type { ManagedCourseDetail } from "../types";
import { useRouter } from "next/navigation";

const DESC_MAX = 200;

export function InfoPanel({ course }: { course: ManagedCourseDetail }) {
  const router = useRouter();
  const update = useUpdateCourse(course.id);
  const del = useDeleteCourse();
  const invite = useInvite(course.id);

  const [description, setDescription] = useState(course.description);
  const [visibility, setVisibility] = useState(course.visibility);
  const [tags, setTags] = useState<string[]>(course.tags);
  const [category, setCategory] = useState(course.category);
  const [copied, setCopied] = useState(false);
  const [confirming, setConfirming] = useState(false);

  const dirty =
    description !== course.description ||
    visibility !== course.visibility ||
    category !== course.category ||
    JSON.stringify(tags) !== JSON.stringify(course.tags);

  const save = () => update.mutate({ description, visibility, tags, category });

  const copyLink = async () => {
    if (!course.invite.url) return;
    await navigator.clipboard.writeText(course.invite.url);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="space-y-8">
      <div className="grid gap-4 sm:grid-cols-2">
        <Fact label="Створив" value={course.ownerName} />
        <Fact label="Учасників" value={String(course.memberCount)} />
        <div className="rounded-xl border border-border p-4">
          <div className="text-xs text-muted-foreground">Оцінка курсу</div>
          <div className="mt-1"><Stars value={course.rating} count={course.ratingCount} /></div>
        </div>
      </div>

      <div className="space-y-2">
        <Label>Категорія</Label>
        <CategorySelect value={category} onChange={setCategory} />
      </div>

      <div className="flex items-center justify-between rounded-xl border border-border p-4">
        <div>
          <div className="font-medium">Публікація</div>
          <div className="text-sm text-muted-foreground">
            {course.isPublished ? "Курс опубліковано й доступний студентам." : "Курс у чернетці — студенти його не бачать."}
          </div>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={() => update.mutate({ isPublished: !course.isPublished })}
          disabled={update.isPending}
        >
          {course.isPublished ? "Зняти з публікації" : "Опублікувати"}
        </Button>
      </div>

      <div className="flex items-center justify-between rounded-xl border border-border p-4">
        <div>
          <div className="font-medium">ШІ-пояснення в тестах</div>
          <div className="text-sm text-muted-foreground">
            {course.aiExplanations
              ? "Коли студент обирає неправильний варіант, ШІ пояснює чому."
              : "Вимкнено. Увімкніть, щоб ШІ пояснював неправильні відповіді."}
          </div>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={() => update.mutate({ aiExplanations: !course.aiExplanations })}
          disabled={update.isPending}
        >
          {course.aiExplanations ? "Вимкнути" : "Увімкнути"}
        </Button>
      </div>

      <AlgorithmSelector courseId={course.id} />

      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <Label htmlFor="desc">Опис</Label>
          <span className="text-xs tabular-nums text-muted-foreground">{description.length}/{DESC_MAX}</span>
        </div>
        <Textarea id="desc" rows={3} maxLength={DESC_MAX} value={description} onChange={(e) => setDescription(e.target.value)} />
      </div>

      <div className="space-y-3">
        <Label>Тип курсу</Label>
        <div className="flex gap-2">
          {(["public", "private"] as const).map((v) => (
            <button
              key={v}
              type="button"
              onClick={() => setVisibility(v)}
              className={`rounded-lg border px-3 py-1.5 text-sm transition-colors ${
                visibility === v ? "border-foreground ring-1 ring-foreground" : "border-border hover:border-foreground/30"
              }`}
            >
              {v === "public" ? "Публічний" : "Приватний"}
            </button>
          ))}
        </div>

        {course.visibility === "private" && (
          <div className="rounded-xl border border-border p-4">
            <div className="flex items-center justify-between gap-3">
              <div>
                <div className="font-medium">Запрошення за посиланням</div>
                <div className="text-sm text-muted-foreground">
                  {course.invite.enabled
                    ? "Будь-хто з посиланням може приєднатися."
                    : "Посилання вимкнено. Увімкнення згенерує нове."}
                </div>
              </div>
              <Button
                variant="outline"
                size="sm"
                onClick={() => (course.invite.enabled ? invite.disable.mutate() : invite.enable.mutate())}
                disabled={invite.enable.isPending || invite.disable.isPending}
              >
                {course.invite.enabled ? "Вимкнути" : "Увімкнути"}
              </Button>
            </div>
            {course.invite.enabled && course.invite.url && (
              <div className="mt-3 flex items-center gap-2">
                <Input readOnly value={course.invite.url} className="text-xs" />
                <Button variant="outline" size="sm" onClick={copyLink}>
                  {copied ? "Скопійовано" : "Копіювати"}
                </Button>
              </div>
            )}
          </div>
        )}
        {visibility !== course.visibility && (
          <p className="text-xs text-muted-foreground">
            Натисніть «Зберегти», щоб змінити тип на «{visibility === "public" ? "Публічний" : "Приватний"}».
            {visibility === "public" && " Посилання-запрошення буде вимкнено."}
          </p>
        )}
      </div>

      <div className="space-y-2">
        <Label>Теги</Label>
        <TagInput value={tags} onChange={setTags} />
      </div>

      <div className="flex items-center gap-3">
        <Button onClick={save} disabled={!dirty || update.isPending}>
          {update.isPending ? "Зберігаємо…" : "Зберегти зміни"}
        </Button>
        {update.isSuccess && !dirty && <span className="text-sm text-emerald-600">Збережено</span>}
      </div>

      <div className="flex items-center justify-between rounded-xl border border-destructive/30 p-4">
        <div>
          <div className="font-medium text-destructive">Видалити курс</div>
          <div className="text-sm text-muted-foreground">Цю дію не можна скасувати.</div>
        </div>
        {confirming ? (
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="sm"
              className="text-destructive"
              onClick={() => del.mutate(course.id, { onSuccess: () => router.push("/my-courses") })}
              disabled={del.isPending}
            >
              {del.isPending ? "Видаляємо…" : "Підтвердити"}
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setConfirming(false)}>Скасувати</Button>
          </div>
        ) : (
          <Button variant="outline" size="sm" className="text-destructive" onClick={() => setConfirming(true)}>
            Видалити
          </Button>
        )}
      </div>
    </div>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-border p-4">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className="mt-1 font-medium">{value}</div>
    </div>
  );
}
