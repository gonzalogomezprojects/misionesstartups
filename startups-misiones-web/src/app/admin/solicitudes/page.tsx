import { AdminSubmissionList } from "@/components/forms/AdminSubmissionList";
import { isMock } from "@/lib/api/server";
import { getReviews } from "@/lib/api/admin";
import type { Params } from "@/components/ui/Directory";
export default async function Admin({
  searchParams,
}: {
  searchParams: Params;
}) {
  const { status, page } = await searchParams;
  const filter =
    status === "approved" || status === "rejected" || status === "pending"
      ? status
      : "";
  const data = await getReviews(
    filter,
    typeof page === "string" && /^[1-9]\d{0,4}$/.test(page) ? Number(page) : 1,
  );
  return (
    <AdminSubmissionList
      key={filter + data.page}
      mock={isMock()}
      filter={filter}
      data={data}
    />
  );
}
