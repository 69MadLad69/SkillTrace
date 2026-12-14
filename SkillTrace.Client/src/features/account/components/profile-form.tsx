"use client";

import { AxiosError } from "axios";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { profileSchema, type ProfileInput } from "../schemas";
import { useUpdateProfile } from "../hooks";
import { useAuth } from "@/lib/auth/auth-context";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function ProfileForm() {
  const { user } = useAuth();
  const { mutateAsync, isPending, isSuccess, isError, error } = useUpdateProfile();
  const {
    register,
    handleSubmit,
    formState: { errors, isDirty },
  } = useForm<ProfileInput>({
    resolver: zodResolver(profileSchema),
    values: { fullName: user?.fullName ?? "", email: user?.email ?? "" },
  });

  const onSubmit = (v: ProfileInput) => mutateAsync({ fullName: v.fullName, email: v.email });

  const taken = error instanceof AxiosError && error.response?.status === 409;

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
      <div className="space-y-2">
        <Label htmlFor="fullName">Імʼя</Label>
        <Input id="fullName" {...register("fullName")} />
        {errors.fullName && <p className="text-sm text-destructive">{errors.fullName.message}</p>}
      </div>
      <div className="space-y-2">
        <Label htmlFor="email">Пошта</Label>
        <Input id="email" type="email" autoComplete="email" {...register("email")} />
        {errors.email && <p className="text-sm text-destructive">{errors.email.message}</p>}
        <p className="text-xs text-muted-foreground">Пошту можна змінити без підтвердження.</p>
      </div>
      {isError && (
        <p className="text-sm text-destructive">
          {taken ? "Ця пошта вже використовується іншим акаунтом." : "Не вдалося зберегти зміни. Спробуйте ще раз."}
        </p>
      )}
      <div className="flex items-center gap-3">
        <Button type="submit" disabled={isPending || !isDirty}>
          {isPending ? "Зберігаємо…" : "Зберегти зміни"}
        </Button>
        {isSuccess && !isDirty && <span className="text-sm text-emerald-600">Збережено</span>}
      </div>
    </form>
  );
}
