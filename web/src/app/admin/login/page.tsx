import { AdminLogin } from "@/components/admin/AdminLogin";
import { isMock } from "@/lib/api/server";
import type { Params } from "@/components/ui/Directory";
export default async function Login({
  searchParams,
}: {
  searchParams: Params;
}) {
  return (
    <AdminLogin mock={isMock()} denied={(await searchParams).denied === "1"} />
  );
}
