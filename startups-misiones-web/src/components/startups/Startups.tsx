import Image from "next/image";
import Link from "next/link";
import { MapPin } from "lucide-react";
import type { Startup } from "@/types";
import { Logo, ExternalLink } from "@/components/ui/Identity";
import { EmptyState } from "@/components/ui/States";
function Meta({ startup: s }: { startup: Startup }) {
  return (
    <div className="meta">
      <span className="sector">{s.category}</span>
      <span>
        <MapPin />
        {s.city}
      </span>
    </div>
  );
}
export function StartupCard({ startup: s }: { startup: Startup }) {
  return (
    <article className="card">
      <div className="flex items-center gap-3">
        {s.logo_url ? (
          <Image
            unoptimized
            src={s.logo_url}
            alt=""
            width={56}
            height={56}
            className="rounded-xl"
          />
        ) : (
          <Logo name={s.name} />
        )}
        <h3>
          <Link href={"/startups/" + s.slug}>{s.name}</Link>
        </h3>
      </div>
      <Meta startup={s} />
      <p>{s.short_description ?? s.description}</p>
      <div className="card-foot">
        <span>
          {s.active_jobs} {s.active_jobs === 1 ? "vacante" : "vacantes"}
        </span>
        <Link href={"/startups/" + s.slug}>Ver perfil →</Link>
      </div>
    </article>
  );
}
export function Startups({ items }: { items: Startup[] }) {
  return items.length ? (
    <div className="grid-cards">
      {items.map((startup) => (
        <StartupCard key={startup.id} startup={startup} />
      ))}
    </div>
  ) : (
    <EmptyState>No se encontraron startups.</EmptyState>
  );
}
export function StartupProfile({ startup: s }: { startup: Startup }) {
  return (
    <article className="panel">
      <div className="flex items-center gap-3">
        {s.logo_url ? (
          <Image
            unoptimized
            src={s.logo_url}
            alt=""
            width={56}
            height={56}
            className="rounded-xl"
          />
        ) : (
          <Logo name={s.name} />
        )}
        <h1>{s.name}</h1>
      </div>
      <Meta startup={s} />
      {s.stage && <strong>Etapa · {s.stage}</strong>}
      <p className="my-4">{s.description}</p>
      <dl className="grid gap-6 sm:grid-cols-2 my-6">
        {(
          [
            ["Problema", s.problem],
            ["Solución", s.solution],
            ["Propuesta de valor", s.value_proposition],
            ["Usuarios", s.target_users],
            ["Alcance", s.geographic_scope],
            ["Fundación", s.founded_year],
          ] as const
        ).map(([label, value]) =>
          value ? (
            <div key={label}>
              <dt className="font-bold">{label}</dt>
              <dd>{value}</dd>
            </div>
          ) : null,
        )}
      </dl>
      <div className="flex flex-wrap gap-2">
        <ExternalLink url={s.website}>Sitio oficial</ExternalLink>
        <ExternalLink url={s.linkedin_url}>LinkedIn</ExternalLink>
        <ExternalLink url={s.github_url}>GitHub</ExternalLink>
        <ExternalLink url={s.instagram_url}>Instagram</ExternalLink>
      </div>
      <h2 className="mt-8 mb-4">Equipo fundador</h2>
      {s.founders.length ? (
        <div className="grid gap-4 sm:grid-cols-2">
          {s.founders.map((f) => (
            <FounderCard key={f.id} founder={f} />
          ))}
        </div>
      ) : (
        <p>El equipo aún no compartió perfiles públicos.</p>
      )}
    </article>
  );
}

export function FounderCard({
  founder: f,
}: {
  founder: Startup["founders"][number];
}) {
  return (
    <section className="rounded-2xl bg-emerald-50 p-5">
      <div className="flex flex-wrap items-center gap-3">
        {f.photo_url ? (
          <Image
            unoptimized
            width={48}
            height={48}
            alt=""
            src={f.photo_url}
            className="rounded-full"
          />
        ) : (
          <Logo name={f.full_name} />
        )}
        <div>
          <h3>{f.full_name}</h3>
          <strong>{f.role}</strong>
        </div>
      </div>
      {f.specialization && <p>{f.specialization}</p>}
      <p className="my-3">{f.professional_bio}</p>
      <div className="flex flex-wrap gap-2">
        <ExternalLink url={f.linkedin_url}>LinkedIn</ExternalLink>
        <ExternalLink url={f.github_url}>GitHub</ExternalLink>
      </div>
    </section>
  );
}
