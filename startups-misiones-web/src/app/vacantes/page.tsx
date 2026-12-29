import { requestApi } from "@/lib/api/server";
import { Jobs } from "@/components/jobs/Jobs";
import {
  FilterBar,
  Pagination,
  type Params,
  filters,
} from "@/components/ui/Directory";
export default async function Directory({
  searchParams,
}: {
  searchParams: Params;
}) {
  const { q, city, page, mode, level } = filters(await searchParams);
  const query = { q, city, page, mode, level };
  const data = await requestApi("jobs", { ...query, page_size: "6" });
  return (
    <div className="wrap page">
      <h1>Vacantes laborales</h1>
      <FilterBar jobs={true} query={query} />
      <p className="mb-4">{data.total} resultados</p>
      <Jobs items={data.items} />
      <Pagination
        url="/vacantes"
        query={Object.fromEntries(
          Object.entries(query).filter(([, value]) => value),
        )}
        data={data}
      />
    </div>
  );
}
