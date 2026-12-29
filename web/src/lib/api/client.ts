import type { Page, Review, Job, Submission } from "@/types";
export class ClientError extends Error {
  constructor(readonly status: number) {
    super(
      status === 401
        ? "Ingresá con una sesión válida."
        : status === 403
          ? "No tenés permisos para realizar esta acción."
          : status === 422
            ? "Revisá los datos ingresados."
            : "No se pudo conectar con el servicio.",
    );
  }
}
async function send<T>(
  path: string,
  method: "POST" | "GET",
  data?: Submission | { password: string },
): Promise<T> {
  const res = await fetch("/api/v1/" + path, {
    method,
    headers: data ? { "Content-Type": "application/json" } : {},
    body: data ? JSON.stringify(data) : undefined,
    cache: "no-store",
    signal: AbortSignal.timeout(15000),
  });
  if (!res.ok) throw new ClientError(res.status);
  if (res.status === 204) {
    if (method === "GET") throw new ClientError(502);
    return undefined as T;
  }
  return res.json();
}
export const client = {
  job: (id: string) => send<Job>("jobs/" + encodeURIComponent(id), "GET"),
  submit: (value: Submission) => send("submissions", "POST", value),
  login: (password: string) => send("admin/login", "POST", { password }),
  logout: () => send("admin/logout", "POST"),
  reviews: (page: number, status: Review["status"] | "") =>
    send<Page<Review>>(
      "admin/submissions?page=" + page + (status ? "&status=" + status : ""),
      "GET",
    ),
  decide: (id: string, action: "approve" | "reject") =>
    send("admin/submissions/" + encodeURIComponent(id) + "/" + action, "POST"),
};
