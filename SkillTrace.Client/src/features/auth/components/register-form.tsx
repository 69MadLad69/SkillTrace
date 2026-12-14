"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { registerSchema, type RegisterInput } from "@/features/auth/schemas";
import { useRegisterMutation } from "@/features/auth/hooks";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function RegisterForm() {
  const router = useRouter();
  const { mutateAsync, isPending, isError } = useRegisterMutation();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterInput>({ resolver: zodResolver(registerSchema) });

  const onSubmit = async (values: RegisterInput) => {
    const { confirmPassword, ...payload } = values;
    void confirmPassword;
    await mutateAsync(payload);
    router.replace("/");
  };

  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center gap-6 px-4">
      <Link
        href="/"
        className="text-sm text-muted-foreground transition-colors hover:text-foreground"
      >
        ← На головну
      </Link>

      <div className="space-y-1">
        <h1 className="text-2xl font-semibold tracking-tight">Створення акаунта</h1>
        <p className="text-sm text-muted-foreground">Почніть навчання на своєму рівні.</p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        <div className="space-y-2">
          <Label htmlFor="fullName">Імʼя</Label>
          <Input id="fullName" autoComplete="name" {...register("fullName")} />
          {errors.fullName && <p className="text-sm text-destructive">{errors.fullName.message}</p>}
        </div>

        <div className="space-y-2">
          <Label htmlFor="email">Пошта</Label>
          <Input id="email" type="email" autoComplete="email" {...register("email")} />
          {errors.email && <p className="text-sm text-destructive">{errors.email.message}</p>}
        </div>

        <div className="space-y-2">
          <Label htmlFor="password">Пароль</Label>
          <Input id="password" type="password" autoComplete="new-password" {...register("password")} />
          {errors.password && <p className="text-sm text-destructive">{errors.password.message}</p>}
        </div>

        <div className="space-y-2">
          <Label htmlFor="confirmPassword">Підтвердження пароля</Label>
          <Input id="confirmPassword" type="password" autoComplete="new-password" {...register("confirmPassword")} />
          {errors.confirmPassword && <p className="text-sm text-destructive">{errors.confirmPassword.message}</p>}
        </div>

        {isError && (
          <p className="text-sm text-destructive">
            Не вдалося створити акаунт. Можливо, ця пошта вже зареєстрована.
          </p>
        )}

        <Button type="submit" className="w-full" disabled={isPending}>
          {isPending ? "Створюємо…" : "Створити акаунт"}
        </Button>
      </form>

      <p className="text-center text-sm text-muted-foreground">
        Вже маєте акаунт?{" "}
        <Link href="/login" className="font-medium underline underline-offset-4">
          Увійти
        </Link>
      </p>
    </main>
  );
}
