import { GroupManageView } from "@/features/groups/components/group-manage-view";

export default async function Page({ params }: { params: Promise<{ groupId: string }> }) {
  const { groupId } = await params;
  return <GroupManageView groupId={groupId} />;
}
