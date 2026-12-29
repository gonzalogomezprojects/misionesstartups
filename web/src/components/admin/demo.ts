import type { Page, Review } from "@/types";
const records: Review[] = [
  {
    id: "101",
    type: "startup",
    contact_email: "equipo@example.org",
    status: "pending",
    payload: {
      name: "Monte Vivo",
      description: "Mapas de biodiversidad para reservas naturales.",
      category: "Data & IA",
      city: "Oberá",
      website: "https://example.org",
    },
  },
  {
    id: "102",
    type: "job",
    contact_email: "talento@example.org",
    status: "pending",
    payload: {
      startup_id: "1",
      title: "Desarrollador React",
      description: "Mejorá la experiencia de compra de productores locales.",
      city: "Posadas",
      technologies: ["React", "Next.js"],
      mode: "remote",
      level: "mid",
      application_url: "https://example.org/jobs",
    },
  },
  {
    id: "103",
    type: "startup",
    contact_email: "hola@example.org",
    status: "approved",
    payload: {
      name: "Raíz Sur",
      description: "Monitoreo agrícola.",
      category: "AgTech",
      city: "Oberá",
    },
  },
  {
    id: "104",
    type: "startup",
    contact_email: "demo@example.org",
    status: "rejected",
    payload: {
      name: "Andar",
      description: "Turismo local.",
      category: "Turismo",
      city: "Garupá",
    },
  },
];
export function demoReviews(
  status: Review["status"] | "",
  page: number,
): Page<Review> {
  const filtered = records.filter((r) => !status || status === r.status);
  return {
    items: filtered.slice((page - 1) * 20, page * 20),
    page,
    page_size: 20,
    total: filtered.length,
  };
}
