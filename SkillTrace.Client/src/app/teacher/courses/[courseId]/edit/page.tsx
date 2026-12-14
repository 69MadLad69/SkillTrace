import Link from "next/link";
import { SiteHeader } from "@/components/layout/site-header";

export default async function EditCoursePage({
  params,
}: {
  params: Promise<{ courseId: string }>;
}) {
  const { courseId } = await params;
  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-semibold tracking-tight">Редагування курсу</h1>
        <p className="mt-2 text-muted-foreground">
          Тут викладач редагуватиме уроки, теми й тести. Курс: {courseId}
        </p>
        <Link href="/teacher/courses" className="mt-6 inline-block text-sm underline underline-offset-4">
          До моїх курсів
        </Link>
      </main>
    </div>
  );
}
