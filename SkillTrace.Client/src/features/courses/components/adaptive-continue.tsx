"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { coursesApi } from "../api";

export function AdaptiveContinue({ courseId }: { courseId: string }) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const go = async () => {
    setLoading(true);
    try {
      const next = await coursesApi.nextItem(courseId);
      router.push(next.itemId ? `/courses/${courseId}/learn/${next.itemId}` : `/courses/${courseId}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Button onClick={go} disabled={loading}>
      {loading ? "Добираємо…" : "Продовжити (адаптивно)"}
    </Button>
  );
}
