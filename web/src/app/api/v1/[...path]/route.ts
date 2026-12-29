import { NextRequest, NextResponse } from "next/server";
import { upstream } from "@/lib/api/server";
import { login, submission } from "@/lib/validation";
import type { Query } from "@/types";
type Context = { params: Promise<{ path: string[] }> };
const allowed = {
  GET: /^(health|sectors|startups|jobs|admin\/submissions|(?:startups|jobs)\/[\w-]{1,150})$/,
  POST: /^(submissions|admin\/(?:login|logout)|admin\/submissions\/[\w-]{1,150}\/(?:approve|reject))$/,
};
function handler(method: keyof typeof allowed) {
  return async (request: NextRequest, ctx: Context) => {
    const { path: parts } = await ctx.params;
    const path = parts.join("/");
    if (parts.some((p) => p.includes("/")) || !allowed[method].test(path))
      return new Response(null, { status: 404 });
    const query: Query = {};
    for (const key of [
      "q",
      "city",
      "category",
      "stage",
      "mode",
      "level",
      "startup_id",
      "page",
      "page_size",
      "status",
    ] as const) {
      const value = request.nextUrl.searchParams.get(key);
      if (value) query[key] = value;
    }
    let body;
    if (method === "POST") {
      const origin = request.headers.get("origin");
      const host = request.headers.get("host") ?? request.nextUrl.host;
      if (!origin || origin !== request.nextUrl.protocol + "//" + host)
        return new Response(null, { status: 403 });
      if (path === "submissions" || path === "admin/login") {
        const parsed = (path === "submissions" ? submission : login).safeParse(
          await request.json().catch(() => null),
        );
        if (!parsed.success) return new Response(null, { status: 422 });
        body = parsed.data;
      }
    }
    try {
      const res = await upstream(
        path,
        query,
        method,
        body,
        request.cookies.get("admin_session")?.value,
      );
      const response = new NextResponse(res.ok ? res.body : null, {
        status: res.status,
        headers: {
          "Cache-Control": "private, no-store",
          "Content-Type": "application/json",
          "X-Content-Type-Options": "nosniff",
        },
      });
      if (res.ok && (path === "admin/login" || path === "admin/logout")) {
        for (const cookie of res.headers.getSetCookie())
          if (/^admin_session=/i.test(cookie) && /;\s*httponly\b/i.test(cookie))
            response.headers.append("Set-Cookie", cookie);
      }
      return response;
    } catch {
      return new Response(null, { status: 502 });
    }
  };
}
export const GET = handler("GET");
export const POST = handler("POST");
