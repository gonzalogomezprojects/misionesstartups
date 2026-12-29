"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { client, ClientError } from "@/lib/api/client";
import { Pagination } from "@/components/ui/Directory";
import { EmptyState } from "@/components/ui/States";
import { levels, modes, type Review, type Page } from "@/types";
const status = {
  pending: "Pendientes",
  approved: "Aprobadas",
  rejected: "Rechazadas",
};
const singular = {
  pending: "Pendiente",
  approved: "Aprobada",
  rejected: "Rechazada",
};
function RecordDetails({ review }: { review: Review }) {
  return (
    <div className="details">
      <p>{review.payload.description}</p>
      <p>
        {review.payload.city} · {review.contact_email}
      </p>
      {review.type === "job" ? (
        <>
          <p>
            Startup #{review.payload.startup_id} · {modes[review.payload.mode]}{" "}
            · {levels[review.payload.level]} ·{" "}
            {review.payload.technologies.join(", ")}
          </p>
          <p>{review.payload.application_url}</p>
        </>
      ) : (
        <dl>
          {Object.entries(review.payload)
            .filter(
              ([key]) => !["description", "city", "founders"].includes(key),
            )
            .map(([key, val]) => (
              <div key={key}>
                <dt>{key.replaceAll("_", " ")}</dt>
                <dd>{String(val)}</dd>
              </div>
            ))}
          {review.payload.founders?.map((person, i) => (
            <div key={i}>
              <dt>Perfil profesional {i + 1}</dt>
              <dd>
                {Object.values(person)
                  .filter((v) => typeof v === "string")
                  .join(" · ")}{" "}
                · Autorización declarada
              </dd>
            </div>
          ))}
        </dl>
      )}
    </div>
  );
}
export function AdminSubmissionList({
  mock,
  data,
  filter,
}: {
  mock: boolean;
  data: Page<Review>;
  filter: Review["status"] | "";
}) {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [changes, setChanges] = useState<Record<string, Review["status"]>>({});
  async function decide(id: string, action: "approve" | "reject") {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      if (!mock) await client.decide(id, action);
      const value = action === "approve" ? "approved" : "rejected";
      setMessage(
        (mock ? "Simulación · " : "") +
          "Solicitud #" +
          id +
          " " +
          singular[value].toLowerCase() +
          ".",
      );
      setChanges((current) => ({ ...current, [id]: value }));
      if (!mock) router.refresh();
    } catch (e) {
      if (e instanceof ClientError && (e.status === 401 || e.status === 403)) {
        window.location.replace("/admin/login?denied=1");
        return;
      }
      setError(
        "No se pudo confirmar la decisión. Actualizá la lista antes de volver a intentar.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <h1>Solicitudes</h1>
      <p>Revisá los datos antes de aprobar una publicación.</p>
      <nav aria-label="Estado" className="review-tabs">
        <Link
          aria-current={!filter ? "page" : undefined}
          href="/admin/solicitudes"
        >
          Todas
        </Link>
        {Object.entries(status).map(([key, label]) => (
          <Link
            key={key}
            aria-current={filter === key ? "page" : undefined}
            href={"/admin/solicitudes?status=" + key}
          >
            {label}
          </Link>
        ))}
      </nav>
      {message && (
        <p role="status" className="notice">
          {message}
        </p>
      )}
      {error && <p role="alert">{error}</p>}
      {!data.items.length && (
        <EmptyState>No hay solicitudes con este estado.</EmptyState>
      )}
      {data.items.map((r) => (
        <details className="panel review" key={r.id}>
          <summary>
            <span>
              {r.type === "job" ? "Vacante" : "Startup"} · #{r.id}
            </span>
            <strong>
              {r.type === "job" ? r.payload.title : r.payload.name}
            </strong>
            <span className={"badge " + (changes[r.id] ?? r.status)}>
              {singular[changes[r.id] ?? r.status]}
            </span>
            <span>Ver detalle</span>
          </summary>
          <RecordDetails review={r} />
          {(changes[r.id] ?? r.status) === "pending" && (
            <div className="flex flex-wrap gap-3">
              <button
                className="btn"
                disabled={busy}
                onClick={() => decide(r.id, "approve")}
              >
                Aprobar
              </button>
              <button
                className="btn outline-btn"
                disabled={busy}
                onClick={() => decide(r.id, "reject")}
              >
                Rechazar
              </button>
            </div>
          )}
        </details>
      ))}
      <Pagination
        url="/admin/solicitudes"
        query={filter ? { status: filter } : {}}
        data={data}
      />
    </>
  );
}
