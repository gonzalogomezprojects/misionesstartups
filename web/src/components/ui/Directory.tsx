import Link from "next/link";
import { Search, ArrowRight } from "lucide-react";
import {
  cities,
  categories,
  stages,
  modes,
  levels,
  type Query,
  type Page,
} from "@/types";
export type Params = Promise<Record<string, string | string[] | undefined>>;
export function filters(params: Awaited<Params>): Query {
  const result: Query = {};
  for (const k of [
    "q",
    "city",
    "category",
    "stage",
    "mode",
    "level",
    "page",
  ] as const) {
    const v = params[k];
    if (typeof v === "string" && v.trim()) result[k] = v.trim();
  }
  if (!/^\d{1,5}$/.test(result.page ?? "") || Number(result.page) < 1)
    delete result.page;
  return result;
}
export function SearchBar({ q = "" }: { q?: string }) {
  return (
    <form className="search" action="/" role="search">
      <Search size={21} />
      <input
        type="search"
        name="q"
        aria-label="Buscar empresas, puestos y tecnologías"
        placeholder="Empresa, puesto o tecnología"
        defaultValue={q}
        required
      />
      <button className="btn lime">
        Buscar <ArrowRight size={18} />
      </button>
    </form>
  );
}
export function FilterBar({
  jobs = false,
  sectors = categories,
  query,
}: {
  jobs?: boolean;
  sectors?: string[];
  query: Query;
}) {
  function select(
    name: keyof Query,
    label: string,
    values: string[] | Record<string, string>,
  ) {
    return (
      <select name={name} aria-label={label} defaultValue={query[name] ?? ""}>
        <option value="">{label}</option>
        {(Array.isArray(values)
          ? values.map((v) => [v, v])
          : Object.entries(values)
        ).map(([key, value]) => (
          <option key={key} value={key}>
            {value}
          </option>
        ))}
      </select>
    );
  }
  const url = jobs ? "/vacantes" : "/startups";
  return (
    <form action={url} className="filters" key={JSON.stringify(query)}>
      <input
        type="search"
        name="q"
        placeholder={
          jobs
            ? "Puesto, empresa o tecnología"
            : "Nombre, descripción o problema"
        }
        aria-label="Buscar"
        defaultValue={query.q}
      />
      {select("city", "Localidad", cities)}
      {jobs ? (
        <>
          {select("mode", "Modalidad", modes)}
          {select("level", "Experiencia", levels)}
        </>
      ) : (
        <>
          {select("category", "Sector", sectors)}
          {select("stage", "Etapa", stages)}
        </>
      )}
      <button className="btn">
        <Search size={17} />
        Filtrar
      </button>
      <Link href={url}>Limpiar</Link>
    </form>
  );
}
export function Pagination({
  url,
  query,
  data,
}: {
  url: string;
  query: Query;
  data: Page<unknown>;
}) {
  const pages = Math.ceil(data.total / data.page_size);
  function href(page: number) {
    return url + "?" + new URLSearchParams({ ...query, page: String(page) });
  }
  return pages > 1 ? (
    <nav className="flex justify-center gap-5 py-8" aria-label="Paginación">
      {data.page > 1 && <Link href={href(data.page - 1)}>← Anterior</Link>}
      <span>
        {data.page} de {pages}
      </span>
      {data.page < pages && <Link href={href(data.page + 1)}>Siguiente →</Link>}
    </nav>
  ) : null;
}
