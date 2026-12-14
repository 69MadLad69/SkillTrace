"use client";

import { useEffect, type ReactNode } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth/auth-context";
import type { Role } from "@/features/auth/types";

export function RequireRole({
  role,
  children,
}: {
  role: Role;
  children: ReactNode;
}) {
  const { user, status } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (status === "unauthenticated") {
      router.replace("/login");
    } else if (
      status === "authenticated" &&
      user &&
      !user.roles.includes(role)
    ) {
      router.replace("/login");
    }
  }, [status, user, role, router]);

  if (status === "loading") {
    return <div className="p-8 text-sm text-muted-foreground">Loading…</div>;
  }
  if (status === "authenticated" && user?.roles.includes(role)) {
    return <>{children}</>;
  }
  return null;
}
