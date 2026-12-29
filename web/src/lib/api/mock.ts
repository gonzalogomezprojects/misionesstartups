import type { Startup, Job, Query } from "@/types";
const companies = [
  [
    "Yateí",
    "Software",
    "Posadas",
    "Creamos herramientas para que los comercios locales vendan en línea.",
  ],
  [
    "Raíz Sur",
    "AgTech",
    "Oberá",
    "Monitoreamos cultivos de yerba mate con sensores de humedad.",
  ],
  [
    "Selva IA",
    "Data & IA",
    "Eldorado",
    "Detectamos cambios en la cobertura del bosque con imágenes satelitales.",
  ],
  [
    "Urunday",
    "Smart City",
    "Garupá",
    "Optimizamos los recorridos del transporte urbano.",
  ],
  [
    "Pulso",
    "HealthTech",
    "Apóstoles",
    "Acercamos consultas médicas a las zonas rurales.",
  ],
  [
    "Saltos",
    "Turismo",
    "Oberá",
    "Conectamos a viajeros con guías de naturaleza.",
  ],
  [
    "Góndola",
    "Retail Tech",
    "Posadas",
    "Automatizamos la gestión del inventario de comercios.",
  ],
  [
    "Mate Labs",
    "AgTech",
    "Apóstoles",
    "Seguimos la trazabilidad de la yerba desde la chacra hasta el molino.",
  ],
];
const roles = [
  [
    "Desarrollador Frontend",
    "React,TypeScript,Next.js",
    "Diseñá la experiencia de compra y mejorá el rendimiento del catálogo.",
  ],
  [
    "Ingeniero de datos",
    "Python,SQL,AWS",
    "Construí procesos para analizar humedad y rendimiento por lote.",
  ],
  [
    "Diseñador UX/UI",
    "Figma,Prototipado",
    "Convertí análisis geográficos en mapas interactivos.",
  ],
  [
    "Desarrollador Backend",
    "Python,FastAPI",
    "Integrá datos de movilidad en tiempo real.",
  ],
  [
    "Desarrollador móvil",
    "Flutter,Dart",
    "Desarrollá el sistema de turnos para pacientes.",
  ],
  [
    "Especialista en producto",
    "Analytics,SQL",
    "Investigá la experiencia de reserva de excursiones.",
  ],
  [
    "Analista QA",
    "Playwright,TypeScript",
    "Automatizá las pruebas de control de stock.",
  ],
];
const normalize = (value: string) =>
  value
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");
const startups: Startup[] = companies.map(
  ([name, category, city, description], i) => ({
    id: String(i + 1),
    slug: normalize(name).replaceAll(" ", "-"),
    name,
    founders: [
      {
        id: "demo-" + i,
        full_name: "Equipo Demo " + (i + 1),
        role: "Cofundador/a",
      },
    ],
    category,
    city,
    description,
    website: i === 0 ? "https://example.org" : null,
    stage: i % 2 ? "Semilla" : "En expansión",
    active_jobs: i < roles.length ? 1 : 0,
  }),
);
const jobs: Job[] = roles.map(([title, tech, description], i) => {
  const s = startups[i];
  return {
    id: String(i + 1),
    startup_id: s.id,
    startup_slug: s.slug,
    startup_name: s.name,
    title,
    description,
    technologies: tech.split(","),
    city: s.city,
    mode: (["remote", "hybrid", "onsite"] as const)[i % 3],
    level: (["senior", "mid", "junior"] as const)[i % 3],
    published_at: new Date(Date.now() - 86400000 * (i + 1)).toISOString(),
    application_url: i === 2 ? null : "https://example.org/jobs",
  };
});
function list<T extends Startup | Job>(data: T[], query: Query) {
  const page = Math.max(1, Number(query.page) || 1),
    page_size = Math.min(100, Math.max(1, Number(query.page_size) || 20));
  const filtered = data.filter((item) => {
    const search =
      "title" in item
        ? [item.title, item.startup_name, ...item.technologies].join(" ")
        : [item.name, item.description, item.problem].join(" ");
    return (
      normalize(search).includes(normalize(query.q?.trim() ?? "")) &&
      (
        ["stage", "city", "category", "mode", "level", "startup_id"] as const
      ).every((key) => !query[key] || Reflect.get(item, key) === query[key])
    );
  });
  return {
    page,
    page_size,
    total: filtered.length,
    items: filtered.slice((page - 1) * page_size, page * page_size),
  };
}
export function mockResponse(path: string, query: Query) {
  if (path.startsWith("admin/")) return new Response(null, { status: 401 });
  if (path === "health") return Response.json({ status: "ok" });
  if (path === "submissions")
    return Response.json({ status: "pending" }, { status: 201 });
  if (path === "sectors")
    return Response.json([...new Set(startups.map((s) => s.category))]);
  if (path === "jobs") return Response.json(list(jobs, query));
  if (path === "startups") return Response.json(list(startups, query));
  const [kind, key] = path.split("/");
  const result =
    kind === "jobs"
      ? jobs.find((j) => j.id === key)
      : startups.find((s) => s.slug === key);
  return result ? Response.json(result) : new Response(null, { status: 404 });
}
