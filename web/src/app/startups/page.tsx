import { requestApi } from "@/lib/api/server";
import { Startups } from "@/components/startups/Startups";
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
  const { q, city, page, category, stage } = filters(await searchParams);
  const query = { q, city, page, category, stage };
  const [data, sectors] = await Promise.all([
    requestApi("startups", { ...query, page_size: "6" }),
    requestApi("sectors"),
  ]);
  return (
    <div className="wrap page">
      <h1>Directorio de startups</h1>
      <FilterBar sectors={sectors} jobs={false} query={query} />
      <p className="mb-4">{data.total} resultados</p>
      <Startups items={data.items} />
      <Pagination
        url="/startups"
        query={Object.fromEntries(
          Object.entries(query).filter(([, value]) => value),
        )}
        data={data}
      />
    </div>
  );
}
