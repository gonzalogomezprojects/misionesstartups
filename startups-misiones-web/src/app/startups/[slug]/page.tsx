import { detail, requestApi } from "@/lib/api/server";
import Link from "next/link";
import { StartupProfile, Startups } from "@/components/startups/Startups";
import { Jobs } from "@/components/jobs/Jobs";
import { Pagination, type Params, filters } from "@/components/ui/Directory";
export default async function Profile({
  params,
  searchParams,
}: {
  params: Promise<{ slug: string }>;
  searchParams: Params;
}) {
  const s = await detail("startups", (await params).slug);
  const query = { page: filters(await searchParams).page ?? "1" };
  const [jobs, similar] = await Promise.all([
    requestApi("jobs", { ...query, startup_id: s.id }),
    requestApi("startups", { category: s.category, page_size: "4" }),
  ]);
  const related = similar.items.filter((item) => item.id !== s.id).slice(0, 3);
  return (
    <div className="wrap page">
      <Link href="/startups" className="inline-block mb-4">
        ← Directorio
      </Link>
      <StartupProfile startup={s} />
      {related.length > 0 && (
        <>
          <h2 className="my-8">Más proyectos de {s.category}</h2>
          <Startups items={related} />
        </>
      )}
      <h2 className="my-8">Vacantes de {s.name}</h2>
      <Jobs items={jobs.items} />
      <Pagination url={"/startups/" + s.slug} query={query} data={jobs} />
    </div>
  );
}
