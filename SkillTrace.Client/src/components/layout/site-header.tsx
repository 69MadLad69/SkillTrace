"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth/auth-context";
import { Button } from "@/components/ui/button";

export function SiteHeader() {
  const { status, user, logout } = useAuth();
  const router = useRouter();

  return (
    <header className="border-b border-border">
      <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-4">
        <Link href="/" className="font-semibold tracking-tight">
          SkillTrace
        </Link>
        <nav className="flex items-center gap-2">
          {status === "authenticated" && user ? (
            <>
              <Button asChild variant="ghost" size="sm">
                <Link href="/learning">Навчання</Link>
              </Button>
              <Button asChild variant="ghost" size="sm">
                <Link href="/knowledge">Аналіз знань</Link>
              </Button>
              <Button asChild variant="ghost" size="sm">
                <Link href="/flashcards">Картки</Link>
              </Button>
              <Button asChild variant="ghost" size="sm">
                <Link href="/my-courses">Мої курси</Link>
              </Button>
              <Button asChild variant="ghost" size="sm">
                <Link href="/groups">Групи</Link>
              </Button>
              <Button asChild variant="ghost" size="sm">
                <Link href="/research">Дослідження</Link>
              </Button>
              {user.roles.includes("admin") && (
                <Button asChild variant="ghost" size="sm">
                  <Link href="/admin">Адмін</Link>
                </Button>
              )}
              <Button asChild variant="ghost" size="sm">
                <Link href="/account">{user.fullName}</Link>
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={async () => {
                  await logout();
                  router.push("/");
                }}
              >
                Вийти
              </Button>
            </>
          ) : status === "loading" ? (
            <div className="h-8 w-28 animate-pulse rounded-md bg-muted" />
          ) : (
            <>
              <Button asChild variant="ghost" size="sm">
                <Link href="/login">Увійти</Link>
              </Button>
              <Button asChild size="sm">
                <Link href="/register">Реєстрація</Link>
              </Button>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
