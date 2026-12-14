import type { ReactNode } from "react";
import { RequireRole } from "@/components/auth/require-role";

export default function TeacherLayout({ children }: { children: ReactNode }) {
  return <RequireRole role="teacher">{children}</RequireRole>;
}
