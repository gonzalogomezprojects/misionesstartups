import { getReviews } from "@/lib/api/admin";
import Link from "next/link";
import { Clock3, CheckCircle2, XCircle } from "lucide-react";
export default async function Overview() {
  const [pending, approved, rejected] = await Promise.all([
    getReviews("pending", 1, 5),
    getReviews("approved", 1, 1),
    getReviews("rejected", 1, 1),
  ]);
  return (
    <>
      <h1>Resumen</h1>
      <p>Estado de las solicitudes de startups y vacantes.</p>
      <div className="metrics">
        <Link href="/admin/solicitudes?status=pending">
          <Clock3 />
          Pendientes<strong>{pending.total}</strong>
        </Link>
        <Link href="/admin/solicitudes?status=approved">
          <CheckCircle2 />
          Aprobadas<strong>{approved.total}</strong>
        </Link>
        <Link href="/admin/solicitudes?status=rejected">
          <XCircle />
          Rechazadas<strong>{rejected.total}</strong>
        </Link>
      </div>
      <section className="panel">
        <h2>Por revisar</h2>
        {pending.items.slice(0, 5).map((r) => (
          <div className="review-row" key={r.id}>
            <strong>
              {r.type === "job" ? r.payload.title : r.payload.name}
            </strong>
            <span>
              {r.type === "job" ? "Vacante" : "Startup"} · {r.payload.city}
            </span>
          </div>
        ))}
        {!pending.total && <p>No hay solicitudes pendientes.</p>}
        <Link className="btn" href="/admin/solicitudes?status=pending">
          Revisar solicitudes →
        </Link>
      </section>
    </>
  );
}
