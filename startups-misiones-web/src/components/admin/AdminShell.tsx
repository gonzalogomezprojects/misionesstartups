"use client";
import { useState } from "react";
import { usePathname } from "next/navigation";
import Link from "next/link";
import { LogOut, LayoutDashboard, Inbox, ArrowUpRight } from "lucide-react";
import { Brand } from "@/components/layout/Shell";
import { client, ClientError } from "@/lib/api/client";
export function AdminShell({
  children,
  mock,
}: {
  children: React.ReactNode;
  mock: boolean;
}) {
  const path = usePathname();
  const [error, setError] = useState(false);
  const [busy, setBusy] = useState(false);
  if (path === "/admin/login") return children;
  async function logout() {
    setBusy(true);
    try {
      if (!mock) await client.logout();
    } catch (e) {
      if (!(e instanceof ClientError && e.status === 401)) {
        setBusy(false);
        setError(true);
        return;
      }
    }
    window.location.replace("/admin/login");
  }
  return (
    <div className="admin-shell">
      <aside>
        <Brand />
        <span>Administración</span>
        <nav aria-label="Administración">
          <Link
            href="/admin"
            aria-current={path === "/admin" ? "page" : undefined}
          >
            <LayoutDashboard size={20} />
            Resumen
          </Link>
          <Link
            href="/admin/solicitudes"
            aria-current={path === "/admin/solicitudes" ? "page" : undefined}
          >
            <Inbox size={20} />
            Solicitudes
          </Link>
        </nav>
        <Link href="/">
          Ver sitio
          <ArrowUpRight size={18} />
        </Link>
        <button disabled={busy} onClick={logout}>
          <LogOut size={18} />
          {mock ? "Salir de la demo" : "Cerrar sesión"}
        </button>
        {error && <p role="alert">No se pudo cerrar la sesión.</p>}
      </aside>
      <div className="workspace">
        {mock && (
          <div className="notice">
            Demo · Datos ficticios. Las acciones se simulan y no se guardan.
          </div>
        )}
        {children}
      </div>
    </div>
  );
}
