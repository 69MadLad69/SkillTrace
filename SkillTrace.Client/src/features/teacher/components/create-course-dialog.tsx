"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useCreateCourse } from "../hooks";

const schema = z.object({
  title: z.string().min(3, "Введіть назву курсу"),
  description: z.string().min(10, "Додайте короткий опис"),
  category: z.string().min(2, "Вкажіть категорію"),
});
type Input = z.infer<typeof schema>;

export function CreateCoursePanel({ onDone }: { onDone: () => void }) {
  const create = useCreateCourse();
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<Input>({
    resolver: zodResolver(schema),
    defaultValues: { category: "Англійська" },
  });

  const onSubmit = async (v: Input) => {
    await create.mutateAsync(v);
    onDone();
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-xl border border-border p-5">
      <div className="space-y-2">
        <Label htmlFor="title">Назва</Label>
        <Input id="title" {...register("title")} />
        {errors.title && <p className="text-sm text-destructive">{errors.title.message}</p>}
      </div>
      <div className="space-y-2">
        <Label htmlFor="description">Опис</Label>
        <Input id="description" {...register("description")} />
        {errors.description && <p className="text-sm text-destructive">{errors.description.message}</p>}
      </div>
      <div className="space-y-2">
        <Label htmlFor="category">Категорія</Label>
        <Input id="category" {...register("category")} />
        {errors.category && <p className="text-sm text-destructive">{errors.category.message}</p>}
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

export function CreateCourseToggle() {
  const [open, setOpen] = useState(false);
  if (open) return <CreateCoursePanel onDone={() => setOpen(false)} />;
  return <Button onClick={() => setOpen(true)}>Новий курс</Button>;
}
