import { isMock } from "@/lib/api/server";
import { AdminShell } from "@/components/admin/AdminShell";
import "./admin.css";
export const metadata = {
  title: "Administración | Startups Misiones",
  robots: { index: false, follow: false },
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return <AdminShell mock={isMock()}>{children}</AdminShell>;
}
