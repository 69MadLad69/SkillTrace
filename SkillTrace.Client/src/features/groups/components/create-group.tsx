"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useCreateGroup } from "../hooks";

export function CreateGroupToggle() {
  const [open, setOpen] = useState(false);
  const router = useRouter();
  const create = useCreateGroup();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");

  if (!open) return <Button onClick={() => setOpen(true)}>Нова група</Button>;

  const submit = async () => {
    if (name.trim().length < 2) return;
    const g = await create.mutateAsync({ name, description });
    router.push(`/my-groups/${g.id}`);
  };

  return (
    <div className="w-full space-y-4 rounded-2xl border border-border p-6">
      <div className="space-y-2">
        <Label htmlFor="g-name">Назва групи</Label>
        <Input id="g-name" value={name} onChange={(e) => setName(e.target.value)} />
      </div>
      <div className="space-y-2">
        <Label htmlFor="g-desc">Опис</Label>
        <Textarea id="g-desc" rows={2} value={description} onChange={(e) => setDescription(e.target.value)} />
      </div>
      <div className="flex gap-2">
        <Button onClick={submit} disabled={create.isPending || name.trim().length < 2}>
          {create.isPending ? "Створюємо…" : "Створити"}
        </Button>
        <Button variant="ghost" onClick={() => setOpen(false)}>Скасувати</Button>
      </div>
    </div>
  );
}
