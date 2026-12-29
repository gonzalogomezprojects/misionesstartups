import { SubmissionForm } from "@/components/forms/SubmissionForm";
import { isMock } from "@/lib/api/server";

export default async function Submit() {
  return (
    <div className="wrap page narrow">
      <h1>Sumar una startup</h1>
      <p className="mb-6">
        El equipo revisará tu solicitud antes de publicarla.{" "}
        {isMock() && "Modo de prueba con datos ficticios."}
      </p>
      <SubmissionForm type="startup" mock={isMock()} />
    </div>
  );
}
