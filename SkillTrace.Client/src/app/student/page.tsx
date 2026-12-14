"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth/auth-context";
import { SiteHeader } from "@/components/layout/site-header";
import { Button } from "@/components/ui/button";

export default function StudentDashboard() {
  const { user } = useAuth();
  const firstName = user?.fullName?.split(" ")[0];

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-6 px-4 py-10">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Вітаємо, {firstName}</h1>
          <p className="mt-1 text-muted-foreground">Керуйте навчанням звідси.</p>
        </div>
        <div className="flex flex-wrap gap-3">
          <Button asChild>
            <Link href="/student/courses">Мої курси</Link>
          </Button>
          <Button asChild variant="outline">
            <Link href="/account">Профіль і прогрес</Link>
          </Button>
          <Button asChild variant="outline">
            <Link href="/">Каталог курсів</Link>
          </Button>
        </div>
      </main>
    </div>
  );
}
