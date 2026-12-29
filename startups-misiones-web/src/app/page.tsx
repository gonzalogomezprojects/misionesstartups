import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { allStartups, requestApi, isMock } from "@/lib/api/server";
import { Hero } from "@/components/layout/Hero";
import { Jobs } from "@/components/jobs/Jobs";
import { Startups } from "@/components/startups/Startups";
import { filters, type Params } from "@/components/ui/Directory";
function Heading({
  title,
  path,
  label,
  q,
}: {
  title: string;
  path: string;
  label: string;
  q?: string;
}) {
  return (
    <div className="heading">
      <h2>{title}</h2>
      <Link href={{ pathname: path, query: q ? { q } : {} }}>
        {label}
        <ArrowRight size={18} />
      </Link>
    </div>
  );
}
export default async function Home({ searchParams }: { searchParams: Params }) {
  const { q } = filters(await searchParams);
  const [companies, recent, found, results] = await Promise.all([
    allStartups(),
    requestApi("jobs", { page_size: "3" }),
    q ? requestApi("startups", { q, page_size: "3" }) : null,
    q ? requestApi("jobs", { q, page_size: "3" }) : null,
  ]);
  return (
    <>
      <Hero
        q={q}
        mock={isMock()}
        startups={companies.length}
        jobs={recent.total}
        sectors={new Set(companies.map((s) => s.category)).size}
      />
      <div className="wrap home">
        {q && (
          <p>
            Resultados para «{q}» · <Link href="/">Limpiar búsqueda</Link>
          </p>
        )}
        <Heading
          title={q ? "Vacantes encontradas" : "Vacantes recientes"}
          path="/vacantes"
          label="Ver todas las vacantes"
          q={q}
        />
        <Jobs items={(results ?? recent).items} />
        <Heading
          title={q ? "Startups encontradas" : "Startups destacadas"}
          path="/startups"
          label="Explorar directorio"
          q={q}
        />
        <Startups items={found?.items ?? companies.slice(0, 3)} />
      </div>
    </>
  );
}
