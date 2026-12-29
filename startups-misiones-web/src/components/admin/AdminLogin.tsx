"use client";
import Link from "next/link";
import { useState } from "react";
import { ShieldCheck, ArrowRight } from "lucide-react";
import { client, ClientError } from "@/lib/api/client";
import { Brand } from "@/components/layout/Shell";
export function AdminLogin({
  mock,
  denied = false,
}: {
  mock: boolean;
  denied?: boolean;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(
    denied ? "La sesión venció o no tenés permisos." : "",
  );
  return (
    <div className="login">
      <div className="login-art">
        <Brand />
        <div>
          <p>Administración</p>
          <h1>
            Startups
            <br />
            Misiones
          </h1>
        </div>
      </div>
      <div className="login-area">
        <div>
          <ShieldCheck size={38} />
          <h2>Acceso al panel</h2>
          {mock ? (
            <>
              <p>
                Demostración con datos ficticios. Podés recorrer el panel sin
                credenciales. Ninguna acción modifica el directorio.
              </p>
              <Link className="btn" href="/admin">
                Explorar demo <ArrowRight size={18} />
              </Link>
            </>
          ) : (
            <form
              className="grid gap-5"
              onSubmit={async (e) => {
                e.preventDefault();
                const password = String(
                  new FormData(e.currentTarget).get("password"),
                );
                e.currentTarget.reset();
                setBusy(true);
                setError("");
                try {
                  await client.login(password);
                  window.location.replace("/admin");
                } catch (e) {
                  setError(
                    e instanceof ClientError && e.status === 401
                      ? "Contraseña incorrecta."
                      : e instanceof ClientError
                        ? e.message
                        : "Error de conexión.",
                  );
                  setBusy(false);
                }
              }}
            >
              <p>Ingresá con tu contraseña de administración.</p>
              <label>
                Contraseña
                <input
                  type="password"
                  autoComplete="current-password"
                  name="password"
                  required
                  maxLength={512}
                />
              </label>
              {error && <p role="alert">{error}</p>}
              <button disabled={busy} className="btn">
                {busy ? "Verificando…" : "Ingresar"}
                <ArrowRight size={18} />
              </button>
            </form>
          )}
          <Link href="/">← Volver al sitio</Link>
        </div>
      </div>
    </div>
  );
}
