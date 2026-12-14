import { ManageCourseView } from "@/features/manage/components/manage-course-view";

export default async function ManageCoursePage({
  params,
}: {
  params: Promise<{ courseId: string }>;
}) {
  const { courseId } = await params;
  return <ManageCourseView courseId={courseId} />;
}
