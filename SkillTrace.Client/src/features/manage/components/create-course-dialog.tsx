"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { TagInput } from "./tag-input";
import { CategorySelect } from "./category-select";
import { useCreateCourse } from "../hooks";

const DESC_MAX = 200;

const schema = z.object({
  title: z.string().min(3, "Введіть назву курсу"),
  description: z.string().min(10, "Додайте короткий опис").max(DESC_MAX, `Не більше ${DESC_MAX} символів`),
});
type FormInput = z.infer<typeof schema>;

export function CreateCoursePanel({ onDone }: { onDone: () => void }) {
  const router = useRouter();
  const create = useCreateCourse();
  const [visibility, setVisibility] = useState<"public" | "private">("public");
  const [tags, setTags] = useState<string[]>([]);
  const [category, setCategory] = useState("Мови");
  const [categoryError, setCategoryError] = useState(false);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<FormInput>({ resolver: zodResolver(schema) });

  const descLen = watch("description")?.length ?? 0;

  const onSubmit = async (v: FormInput) => {
    if (!category.trim()) {
      setCategoryError(true);
      return;
    }
    const course = await create.mutateAsync({ ...v, category, visibility, tags });
    router.push(`/my-courses/${course.id}`);
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5 rounded-2xl border border-border p-6">
      <div className="space-y-2">
        <Label htmlFor="title">Назва</Label>
        <Input id="title" {...register("title")} />
        {errors.title && <p className="text-sm text-destructive">{errors.title.message}</p>}
      </div>

      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <Label htmlFor="description">Опис</Label>
          <span className={`text-xs tabular-nums ${descLen > DESC_MAX ? "text-destructive" : "text-muted-foreground"}`}>
            {descLen}/{DESC_MAX}
          </span>
        </div>
        <Textarea id="description" rows={4} maxLength={DESC_MAX} {...register("description")} />
        {errors.description && <p className="text-sm text-destructive">{errors.description.message}</p>}
      </div>

      <div className="space-y-2">
        <Label>Категорія</Label>
        <CategorySelect
          value={category}
          onChange={(c) => {
            setCategory(c);
            setCategoryError(false);
          }}
        />
        {categoryError && <p className="text-sm text-destructive">Оберіть або введіть категорію</p>}
      </div>

      <div className="space-y-2">
        <Label>Тип курсу</Label>
        <div className="grid gap-2 sm:grid-cols-2">
          <VisibilityOption
            value="public"
            current={visibility}
            onSelect={setVisibility}
            title="Публічний"
            desc="Доступний усім і зʼявляється в каталозі."
          />
          <VisibilityOption
            value="private"
            current={visibility}
            onSelect={setVisibility}
            title="Приватний"
            desc="Лише для доданих студентів або за запрошенням."
          />
        </div>
      </div>

      <div className="space-y-2">
        <Label>Теги</Label>
        <TagInput value={tags} onChange={setTags} />
      </div>

      <div className="flex gap-2">
        <Button type="submit" disabled={create.isPending}>
          {create.isPending ? "Створюємо…" : "Створити курс"}
        </Button>
        <Button type="button" variant="ghost" onClick={onDone}>
          Скасувати
        </Button>
      </div>
    </form>
  );
}

function VisibilityOption({
  value,
  current,
  onSelect,
  title,
  desc,
}: {
  value: "public" | "private";
  current: string;
  onSelect: (v: "public" | "private") => void;
  title: string;
  desc: string;
}) {
  const active = current === value;
  return (
    <button
      type="button"
      onClick={() => onSelect(value)}
      className={`rounded-xl border p-4 text-left transition-colors ${
        active ? "border-foreground ring-1 ring-foreground" : "border-border hover:border-foreground/30"
      }`}
    >
      <div className="font-medium">{title}</div>
      <div className="mt-1 text-xs text-muted-foreground">{desc}</div>
    </button>
  );
}

export function CreateCourseToggle() {
  const [open, setOpen] = useState(false);
  if (open) return <CreateCoursePanel onDone={() => setOpen(false)} />;
  return <Button onClick={() => setOpen(true)}>Новий курс</Button>;
}
