import { SubmissionForm } from "@/components/forms/SubmissionForm";
import { isMock, allStartups } from "@/lib/api/server";
import Link from "next/link";
export default async function Submit() {
  const startups = await allStartups();
  return (
    <div className="wrap page narrow">
      <h1>Publicar una vacante</h1>
      <p className="mb-6">
        El equipo revisará tu solicitud antes de publicarla.{" "}
        {isMock() && "Modo de prueba con datos ficticios."}
      </p>
      {!startups.length ? (
        <Link href="/sumar-startup">
          Sumá la primera startup para publicar vacantes.
        </Link>
      ) : (
        <SubmissionForm type="job" startups={startups} mock={isMock()} />
      )}{" "}
    </div>
  );
}
