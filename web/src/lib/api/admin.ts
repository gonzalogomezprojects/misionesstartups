import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { isMock, upstream, ApiError } from "./server";
import type { Review, Page } from "@/types";
import { demoReviews } from "@/components/admin/demo";
export async function getReviews(
  status: Review["status"] | "",
  page = 1,
  size = 20,
): Promise<Page<Review>> {
  if (isMock()) return demoReviews(status, page);
  const session = (await cookies()).get("admin_session")?.value;
  if (!session) redirect("/admin/login");
  const res = await upstream(
    "admin/submissions",
    { status, page: String(page), page_size: String(size) },
    "GET",
    undefined,
    session,
  );
  if (res.status === 401 || res.status === 403)
    redirect("/admin/login?denied=1");
  if (!res.ok) throw new ApiError(res.status);
  return res.json();
}
