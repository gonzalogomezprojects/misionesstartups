"use client";
import { useState, type FormEvent } from "react";
import { CheckCircle } from "lucide-react";
import {
  categories,
  stages,
  cities,
  levels,
  modes,
  type Startup,
  type Submission,
} from "@/types";
import { submission } from "@/lib/validation";
import { client, ClientError } from "@/lib/api/client";
export function SubmissionForm({
  type,
  startups = [],
  mock = false,
}: {
  type: Submission["type"];
  startups?: Startup[];
  mock?: boolean;
}) {
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [sent, setSent] = useState(false);
  const [team, setTeam] = useState<number[]>([]);
  const job = type === "job";
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const { contact_email, ...payload } = Object.fromEntries(
      new FormData(event.currentTarget),
    );
    const record = Object.fromEntries(
      Object.entries(payload).filter(([, v]) => v !== ""),
    );
    const founders = team.map((index) =>
      Object.fromEntries(
        Object.entries(record)
          .filter(([key]) => key.startsWith("person" + index + "_"))
          .map(([key, value]) => [
            key.slice(("person" + index + "_").length),
            key.endsWith("_authorized") ? true : value,
          ]),
      ),
    );
    const parsed = submission.safeParse({
      type,
      contact_email,
      payload: job
        ? {
            ...payload,
            technologies: String(payload.technologies)
              .split(",")
              .map((t) => t.trim())
              .filter(Boolean),
          }
        : {
            ...record,
            founded_year: record.founded_year
              ? Number(record.founded_year)
              : undefined,
            founders,
          },
    });
    if (!parsed.success) {
      const issues: Record<string, string> = {};
      for (const issue of parsed.error.issues) {
        const field = String(
          issue.path[0] === "payload" ? issue.path[1] : issue.path[0],
        );
        issues[field] =
          field === "contact_email"
            ? "Ingresá un correo válido."
            : ["website", "application_url"].includes(field)
              ? "Usá una dirección HTTPS válida."
              : "Completá este campo con un valor válido.";
      }
      setErrors(issues);
      return;
    }
    setErrors({});
    setBusy(true);
    try {
      await client.submit(parsed.data);
      setTeam([]);
      setSent(true);
    } catch (error) {
      setErrors({
        form:
          error instanceof ClientError
            ? error.message
            : "No se pudo enviar. Intentá nuevamente.",
      });
    } finally {
      setBusy(false);
    }
  }
  function field(
    name: string,
    label: string,
    kind = "text",
    options?: Record<string, string>,
  ) {
    const props = {
      name,
      required:
        [
          "name",
          "category",
          "description",
          "city",
          "contact_email",
          "startup_id",
          "title",
          "mode",
          "level",
          "technologies",
          "application_url",
        ].includes(name) ||
        name.endsWith("_role") ||
        name.endsWith("_full_name"),
      "aria-invalid": !!errors[name],
      "aria-describedby": errors[name] ? name + "-error" : undefined,
    };
    return (
      <label className={kind === "textarea" ? "col-span-full" : ""}>
        {label}
        {options ? (
          <select {...props} defaultValue="">
            <option value="">Seleccioná una opción</option>
            {Object.entries(options).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        ) : kind === "textarea" ? (
          <textarea {...props} rows={5} maxLength={5000} />
        ) : (
          <input
            {...props}
            type={kind}
            list={name === "city" || name === "category" ? name : undefined}
            maxLength={
              kind === "url"
                ? 2048
                : name === "contact_email"
                  ? 254
                  : name === "technologies"
                    ? 500
                    : 150
            }
          />
        )}
        {errors[name] && <small id={name + "-error"}>{errors[name]}</small>}
      </label>
    );
  }
  if (sent)
    return (
      <div role="status" className="panel">
        <CheckCircle />
        <h2>{mock ? "Simulación completada" : "Solicitud enviada"}</h2>
        <p>
          {mock
            ? "En modo de ejemplo se simula una solicitud pendiente de revisión. No se guardaron los datos."
            : "Tu solicitud quedó pendiente de revisión."}
        </p>
        <button className="btn" onClick={() => setSent(false)}>
          Enviar otra solicitud
        </button>
      </div>
    );
  return (
    <form
      className="panel grid gap-5 sm:grid-cols-2"
      noValidate
      onSubmit={submit}
    >
      <datalist id="city">
        {cities.map((c) => (
          <option key={c}>{c}</option>
        ))}
      </datalist>
      <datalist id="category">
        {categories.map((c) => (
          <option key={c}>{c}</option>
        ))}
      </datalist>
      {job ? (
        <>
          {field(
            "startup_id",
            "Startup",
            "select",
            Object.fromEntries(startups.map((s) => [s.id, s.name])),
          )}
          {field("title", "Título del puesto")}
        </>
      ) : (
        <>
          {field("name", "Nombre de la startup")}
          {field("category", "Sector")}
        </>
      )}
      {field("description", "Descripción", "textarea")}
      {field("city", "Localidad")}
      {job ? (
        <>
          {field("mode", "Modalidad", "select", modes)}
          {field("level", "Experiencia", "select", levels)}
          {field("technologies", "Tecnologías separadas por comas")}
          {field("application_url", "URL de postulación", "url")}
        </>
      ) : (
        <>
          <fieldset className="col-span-full grid gap-4 sm:grid-cols-2">
            <legend className="font-bold mb-4">
              Perfil público · opcional
            </legend>
            {field(
              "stage",
              "Etapa",
              "select",
              Object.fromEntries(stages.map((v) => [v, v])),
            )}
            {field("founded_year", "Año de fundación", "number")}
            {field("short_description", "Descripción breve")}
            {field("geographic_scope", "Alcance geográfico")}
            {field("problem", "Problema", "textarea")}
            {field("solution", "Solución", "textarea")}
            {field("value_proposition", "Propuesta de valor", "textarea")}
            {field("target_users", "Usuarios", "textarea")}
            {field("website", "Sitio web (opcional)", "url")}
            {field("logo_url", "URL del logo", "url")}
            {field("linkedin_url", "LinkedIn", "url")}
            {field("instagram_url", "Instagram", "url")}
            {field("github_url", "GitHub", "url")}
          </fieldset>
          {team.map((index, i) => {
            const key = "person" + index + "_";
            return (
              <fieldset
                key={key}
                className="col-span-full grid gap-4 sm:grid-cols-2 rounded-xl border p-4"
              >
                <legend>Fundador/a {i + 1}</legend>
                {field(key + "full_name", "Nombre profesional")}
                {field(key + "role", "Rol en la startup")}
                {field(key + "specialization", "Especialización (opcional)")}
                {field(key + "photo_url", "URL de foto (opcional)", "url")}
                {field(
                  key + "professional_bio",
                  "Biografía profesional (opcional)",
                  "textarea",
                )}
                {field(key + "linkedin_url", "LinkedIn (opcional)", "url")}
                {field(key + "github_url", "GitHub (opcional)", "url")}
                <label className="col-span-full">
                  <input
                    type="checkbox"
                    name={key + "authorized"}
                    required
                    style={{ width: "auto" }}
                  />{" "}
                  Tengo autorización para publicar estos datos profesionales.
                </label>
                <button
                  type="button"
                  onClick={() => setTeam(team.filter((k) => k !== index))}
                >
                  Quitar perfil
                </button>
              </fieldset>
            );
          })}
          {errors.founders && (
            <p role="alert" className="col-span-full">
              Revisá el nombre, rol, autorización y enlaces HTTPS de cada
              perfil. La biografía admite hasta 1000 caracteres.
            </p>
          )}
          <button
            type="button"
            className="btn"
            disabled={team.length >= 15}
            onClick={() => setTeam([...team, (team.at(-1) ?? 0) + 1])}
          >
            Sumar fundador/a
          </button>
        </>
      )}
      {field("contact_email", "Correo de contacto", "email")}
      {Object.keys(errors).length > 0 && (
        <p role="alert" className="col-span-full">
          {errors.form ?? "Revisá los campos marcados."}
        </p>
      )}
      <button className="btn col-span-full" disabled={busy}>
        {busy ? "Enviando…" : "Enviar solicitud"}
      </button>
    </form>
  );
}
