import Link from "next/link";
import { MapPin, BriefcaseBusiness, Layers } from "lucide-react";
import { modes, levels, type Job } from "@/types";
import { SavedJobButton } from "./SavedJobButton";
import { Logo, ExternalLink } from "@/components/ui/Identity";
import { EmptyState } from "@/components/ui/States";
function Meta({ job: j }: { job: Job }) {
  return (
    <>
      <div className="meta">
        <span>
          <MapPin />
          {j.city}
        </span>
        <span>
          <BriefcaseBusiness />
          {modes[j.mode]}
        </span>
        <span>
          <Layers />
          {levels[j.level]}
        </span>
      </div>
      <div className="tags">
        {j.technologies.map((tag) => (
          <span key={tag}>{tag}</span>
        ))}
      </div>
    </>
  );
}
function DateLabel({ job }: { job: Job }) {
  return (
    <time dateTime={job.published_at}>
      {new Date(job.published_at).toLocaleDateString("es-AR", {
        day: "numeric",
        month: "short",
        year: "numeric",
        timeZone: "America/Argentina/Buenos_Aires",
      })}
    </time>
  );
}
export function JobCard({ job: j }: { job: Job }) {
  return (
    <article className="card job">
      <div className="flex items-center gap-3">
        <Logo name={j.startup_name} />
        <Link className="company" href={"/startups/" + j.startup_slug}>
          {j.startup_name}
        </Link>
        <div className="ml-auto">
          <SavedJobButton id={j.id} />
        </div>
      </div>
      <h3>
        <Link href={"/vacantes/" + j.id}>{j.title}</Link>
      </h3>
      <Meta job={j} />
      <div className="card-foot">
        <DateLabel job={j} />
        <Link href={"/vacantes/" + j.id}>Ver vacante →</Link>
      </div>
    </article>
  );
}
export function Jobs({ items }: { items: Job[] }) {
  return items.length ? (
    <div className="grid-cards">
      {items.map((job) => (
        <JobCard job={job} key={job.id} />
      ))}
    </div>
  ) : (
    <EmptyState>No se encontraron vacantes.</EmptyState>
  );
}
export function JobDetail({ job: j }: { job: Job }) {
  return (
    <article className="panel">
      <Link
        className="flex gap-3 items-center"
        href={"/startups/" + j.startup_slug}
      >
        <Logo name={j.startup_name} />
        {j.startup_name}
      </Link>
      <h1>{j.title}</h1>
      <DateLabel job={j} />
      <Meta job={j} />
      <p className="whitespace-pre-line">{j.description}</p>
      <div className="flex flex-wrap gap-3">
        <ExternalLink url={j.application_url}>Postularme</ExternalLink>
        <SavedJobButton label id={j.id} />
      </div>
    </article>
  );
}
