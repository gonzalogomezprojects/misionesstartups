"use client";
import { usePathname } from "next/navigation";
import Link from "next/link";
export function PublicShell({
  mock,
  children,
}: {
  mock: boolean;
  children: React.ReactNode;
}) {
  const path = usePathname();
  return path === "/admin" || path.startsWith("/admin/") ? (
    <>{children}</>
  ) : (
    <>
      <Header />
      {children}
      {mock && (
        <aside className="demo">
          Datos ficticios · Las solicitudes de prueba no se guardan.
        </aside>
      )}
      <Footer />
    </>
  );
}
import { Bookmark, Plus, ArrowUpRight } from "lucide-react";
export function Brand() {
  return (
    <Link className="brand" href="/">
      <svg width="39" height="40" viewBox="0 0 42 42" aria-hidden>
        <path
          fill="#116144"
          d="M1 5Q21 3 20 23Q1 24 1 5M21 22Q19 1 41 1Q42 22 21 22M1 24Q20 22 20 41Q1 42 1 24"
        />
        <path fill="#91cf39" d="M22 41Q20 23 41 23Q41 41 22 41" />
      </svg>
      <span>
        Startups
        <br />
        Misiones
      </span>
    </Link>
  );
}
export function Header() {
  return (
    <header>
      <div className="wrap top">
        <Brand />
        <nav aria-label="Principal">
          <Link href="/startups">Startups</Link>
          <Link href="/vacantes">Vacantes</Link>
          <Link href="/guardadas">
            <Bookmark size={17} />
            Guardadas
          </Link>
        </nav>
        <div className="actions">
          <Link href="/sumar-startup">
            <Plus size={16} />
            Sumar startup
          </Link>
          <Link className="btn" href="/publicar-vacante">
            Publicar vacante
            <ArrowUpRight size={17} />
          </Link>
        </div>
      </div>
    </header>
  );
}
export function Footer() {
  return (
    <footer>
      <div className="wrap flex flex-wrap items-center justify-between gap-6">
        <Brand />
        <span>Misiones, Argentina</span>
        <Link href="/sumar-startup">Sumar startup</Link>
        <Link href="/publicar-vacante">Publicar vacante</Link>
        <Link href="/admin/solicitudes">Administración</Link>
      </div>
    </footer>
  );
}
