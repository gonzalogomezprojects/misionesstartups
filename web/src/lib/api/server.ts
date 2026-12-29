import type { Query, Resources, Submission } from "@/types";
export function isMock() {
  return process.env.USE_MOCK_DATA === "true";
}
export class ApiError extends Error {
  constructor(readonly status: number) {
    super("API error " + status);
  }
}
export async function upstream(
  path: string,
  query: Query,
  method: "GET" | "POST",
  body?: Submission | { password: string },
  session?: string,
) {
  if (isMock()) return (await import("./mock")).mockResponse(path, query);
  const base = process.env.API_BASE_URL;
  if (!base) throw new ApiError(503);
  const url = new URL("/api/v1/" + path, base);
  for (const [key, value] of Object.entries(query))
    if (value) url.searchParams.set(key, value);
  const headers = new Headers();
  if (body) headers.set("Content-Type", "application/json");
  if (session && path.startsWith("admin/"))
    headers.set("Cookie", "admin_session=" + encodeURIComponent(session));
  return fetch(url.href, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
    cache: "no-store",
    redirect: "error",
    signal: AbortSignal.timeout(10000),
  });
}
export async function requestApi<K extends keyof Resources>(
  path: K,
  query: Query = {},
): Promise<Resources[K]> {
  const res = await upstream(path, query, "GET");
  if (!res.ok) throw new ApiError(res.status);
  const data = await res.json();
  if (path === "startups") return directoryPage.parse(data) as Resources[K];
  if (path.startsWith("startups/"))
    return publicStartup.parse(data) as Resources[K];
  return data;
}
export async function allStartups() {
  const first = await requestApi("startups", { page_size: "100" });
  const items = [...first.items];
  for (
    let page = 2;
    page <= Math.ceil(first.total / Math.max(1, first.page_size));
    page++
  ) {
    const next = await requestApi("startups", {
      page: String(page),
      page_size: "100",
    });
    items.push(...next.items);
  }
  return items;
}
import { notFound } from "next/navigation";
import { id, directoryPage, publicStartup } from "@/lib/validation";
export async function detail<T extends "jobs" | "startups">(
  kind: T,
  key: string,
): Promise<Resources[`${T}/${string}`]> {
  if (!id.safeParse(key).success) notFound();
  try {
    return await requestApi(`${kind}/${key}` as const);
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) notFound();
    throw error;
  }
}
