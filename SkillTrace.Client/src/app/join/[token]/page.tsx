"use client";

import { use, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { SiteHeader } from "@/components/layout/site-header";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/lib/auth/auth-context";
import { coursesApi } from "@/features/courses/api";

export default function JoinPage({ params }: { params: Promise<{ token: string }> }) {
  const { token } = use(params);
  const router = useRouter();
  const { status } = useAuth();
  const [state, setState] = useState<"working" | "error">("working");
  const tried = useRef(false);

  useEffect(() => {
    if (status === "loading" || tried.current) return;
    if (status === "unauthenticated") {
      router.replace(`/login?next=/join/${token}`);
      return;
    }
    tried.current = true;
    coursesApi
      .joinByToken(token)
      .then((course) => router.replace(`/courses/${course.id}`))
      .catch(() => setState("error"));
  }, [status, token, router]);

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-md px-4 py-20 text-center">
        {state === "working" ? (
          <>
            <h1 className="text-xl font-semibold tracking-tight">Приєднуємо вас до курсу…</h1>
            <Skeleton className="mx-auto mt-6 h-24 w-full rounded-xl" />
          </>
        ) : (
          <>
            <h1 className="text-xl font-semibold tracking-tight">Не вдалося приєднатися</h1>
            <p className="mt-2 text-muted-foreground">Посилання недійсне або скасоване.</p>
            <Button asChild className="mt-6"><Link href="/">На головну</Link></Button>
          </>
        )}
      </main>
    </div>
  );
}
