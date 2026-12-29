import "./globals.css";
import "@fontsource-variable/manrope/index.css";
import "@fontsource-variable/dm-sans/index.css";
import { PublicShell } from "@/components/layout/Shell";
import { isMock } from "@/lib/api/server";
import type { Metadata } from "next";
export const dynamic = "force-dynamic";
export const metadata: Metadata = {
  title: "Startups Misiones",
  description: "Explorá empresas tecnológicas y vacantes en Misiones.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es-AR">
      <body>
        <a className="skip" href="#contenido">
          Ir al contenido
        </a>
        <PublicShell mock={isMock()}>
          <main id="contenido">{children}</main>
        </PublicShell>
      </body>
    </html>
  );
}
