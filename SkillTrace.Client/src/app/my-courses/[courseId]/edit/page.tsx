import { ContentEditor } from "@/features/manage/components/editor/content-editor";

export default async function EditCourseContentPage({
  params,
}: {
  params: Promise<{ courseId: string }>;
}) {
  const { courseId } = await params;
  return <ContentEditor courseId={courseId} />;
}
