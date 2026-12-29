import { expect, test, vi } from "vitest";
import { requestApi } from "@/lib/api/server";
import { submission, external } from "@/lib/validation";
import { GET, POST } from "@/app/api/v1/[...path]/route";
import { NextRequest } from "next/server";
const mock = () => vi.stubEnv("USE_MOCK_DATA", "true");
test("finds jobs by technology, company and combined filters", async () => {
  mock();
  const found = await requestApi("jobs", {
    q: "react",
    mode: "remote",
    city: "Posadas",
    level: "senior",
  });
  expect(found.items[0].startup_name).toBe("Yateí");
  expect((await requestApi("jobs", { q: "yatei" })).total).toBeGreaterThan(0);
  expect((await requestApi("jobs", { q: "nonesuch" })).items).toEqual([]);
});
test("filters by category and paginates startups", async () => {
  mock();
  expect(
    (await requestApi("startups", { category: "AgTech", city: "Oberá" }))
      .items[0].city,
  ).toBe("Oberá");
  const first = await requestApi("startups", { page_size: "1" });
  const next = await requestApi("startups", { page_size: "1", page: "2" });
  expect(first.items[0].id).not.toBe(next.items[0].id);
});
test("rejects malformed contact and unsafe links", () => {
  expect(
    submission.safeParse({ type: "job", contact_email: "oops", payload: {} })
      .success,
  ).toBe(false);
  for (const url of [
    "http://example.com",
    "javascript:alert(1)",
    "https://user:pass@example.org",
  ])
    expect(external.safeParse(url).success).toBe(false);
});
test.each([401, 403])("keeps backend status %i", async (status) => {
  vi.stubEnv("USE_MOCK_DATA", "false");
  vi.stubEnv("API_BASE_URL", "http://localhost:8000");
  const fetcher = vi.fn(async () => new Response("", { status }));
  vi.stubGlobal("fetch", fetcher);
  const result = await GET(
    new NextRequest("http://localhost/api/v1/admin/submissions?url=bad"),
    { params: Promise.resolve({ path: ["admin", "submissions"] }) },
  );
  expect(result.status).toBe(status);
  expect(fetcher).toHaveBeenCalledWith(
    "http://localhost:8000/api/v1/admin/submissions",
    expect.objectContaining({ redirect: "error", cache: "no-store" }),
  );
});
test("proxy refuses unsupported routes, methods and cross-site mutations", async () => {
  const fetcher = vi.fn();
  vi.stubGlobal("fetch", fetcher);
  const req = new NextRequest("http://localhost/api/v1/jobs");
  expect(
    (await GET(req, { params: Promise.resolve({ path: ["jobs", ".."] }) }))
      .status,
  ).toBe(404);
  expect(
    (await POST(req, { params: Promise.resolve({ path: ["jobs"] }) })).status,
  ).toBe(404);
  expect(
    (
      await POST(
        new NextRequest("http://localhost/api/v1/submissions", {
          method: "POST",
          headers: { Origin: "https://other.org" },
        }),
        { params: Promise.resolve({ path: ["submissions"] }) },
      )
    ).status,
  ).toBe(403);
  expect(fetcher).not.toHaveBeenCalled();
});
test("forwards only backend session cookie on login", async () => {
  vi.stubEnv("USE_MOCK_DATA", "false");
  vi.stubEnv("API_BASE_URL", "http://localhost:8000");
  const headers = new Headers();
  headers.append(
    "Set-Cookie",
    "admin_session=mock; Path=/; SameSite=Strict; HttpOnly",
  );
  headers.append("Set-Cookie", "other=ignore; Path=/");
  const fetcher = vi.fn(async () => Response.json({ ok: true }, { headers }));
  vi.stubGlobal("fetch", fetcher);
  const response = await POST(
    new NextRequest("http://localhost/api/v1/admin/login", {
      method: "POST",
      headers: { Origin: "http://localhost" },
      body: JSON.stringify({ password: "test" }),
    }),
    { params: Promise.resolve({ path: ["admin", "login"] }) },
  );
  expect(response.status).toBe(200);
  expect(response.headers.getSetCookie()).toEqual([
    "admin_session=mock; Path=/; SameSite=Strict; HttpOnly",
  ]);
});
