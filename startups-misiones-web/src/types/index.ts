import type { z } from "zod";
import type { submission } from "@/lib/validation";
export type Submission = z.infer<typeof submission>;
type Fields<T> = Extract<Submission, { type: T }>["payload"];
export type Startup = z.infer<typeof import("@/lib/validation").publicStartup>;
export const stages = [
  "Idea",
  "Presemilla",
  "Semilla",
  "En expansión",
  "Consolidada",
];
export type Job = Omit<Fields<"job">, "application_url"> & {
  id: string;
  startup_name: string;
  startup_slug: string;
  application_url?: string | null;
  published_at: string;
};
export type Review = Submission & {
  id: string;
  status: "pending" | "approved" | "rejected";
};
export type Page<T> = {
  items: T[];
  total: number;
  page: number;
  page_size: number;
};
export type Query = Partial<
  Record<
    | "stage"
    | "status"
    | "q"
    | "city"
    | "category"
    | "mode"
    | "level"
    | "startup_id"
    | "page"
    | "page_size",
    string
  >
>;
export type Resources = {
  sectors: string[];
  health: { status: string };
  startups: Page<Startup>;
  jobs: Page<Job>;
  "admin/submissions": Page<Review>;
} & Record<`jobs/${string}`, Job> &
  Record<`startups/${string}`, Startup>;
export const modes = {
  remote: "Remoto",
  hybrid: "Híbrido",
  onsite: "Presencial",
};
export const levels = {
  junior: "Inicial",
  mid: "Intermedio",
  senior: "Avanzado",
};
export const cities = ["Posadas", "Oberá", "Eldorado", "Garupá", "Apóstoles"];
export const categories = [
  "AgTech",
  "Smart City",
  "Retail Tech",
  "HealthTech",
  "Software",
  "Data & IA",
  "Turismo",
];
