import { LearnRunner } from "@/features/courses/components/learn/learn-runner";

export default async function LearnPage({
  params,
}: {
  params: Promise<{ courseId: string; itemId: string }>;
}) {
  const { courseId, itemId } = await params;
  return <LearnRunner courseId={courseId} itemId={itemId} />;
}
