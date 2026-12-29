// @vitest-environment jsdom
import { afterEach, test, expect, vi } from "vitest";
import { render, screen, fireEvent, cleanup } from "@testing-library/react";
import { SavedJobButton } from "@/components/jobs/SavedJobButton";
import { SubmissionForm } from "@/components/forms/SubmissionForm";
import { ErrorState } from "@/components/ui/States";
afterEach(cleanup);
test("saves and removes only a job ID", () => {
  render(<SavedJobButton id="j1" />);
  fireEvent.click(screen.getByRole("button", { name: /Guardar vacante/ }));
  expect(JSON.parse(localStorage.getItem("sm:jobs:v1")!)).toEqual(["j1"]);
  fireEvent.click(screen.getByRole("button", { name: /Quitar/ }));
  expect(localStorage.getItem("sm:jobs:v1")).toBe("[]");
});
test("displays errors and retries", () => {
  const retry = vi.fn();
  render(<ErrorState retry={retry} />);
  fireEvent.click(screen.getByText("Reintentar"));
  expect(retry).toHaveBeenCalledOnce();
});
test("validates startup and confirms pending review only after success", async () => {
  const fetcher = vi.fn(async () => new Response("{}", { status: 201 }));
  vi.stubGlobal("fetch", fetcher);
  render(<SubmissionForm type="startup" />);
  const form = screen
    .getByRole("button", { name: "Enviar solicitud" })
    .closest("form")!;
  fireEvent.submit(form);
  expect(screen.getByRole("alert")).toBeTruthy();
  expect(fetcher).not.toHaveBeenCalled();
  for (const [key, value] of Object.entries({
    name: "Demo",
    description: "Una empresa de prueba",
    category: "AgTech",
    city: "Posadas",
    contact_email: "demo@example.org",
  }))
    fireEvent.change(form.elements.namedItem(key) as HTMLInputElement, {
      target: { value },
    });
  fireEvent.submit(form);
  expect(await screen.findByText(/pendiente de revisión/)).toBeTruthy();
  expect(fetcher).toHaveBeenCalledOnce();
});
import { AdminLogin } from "@/components/admin/AdminLogin";
import { AdminSubmissionList } from "@/components/forms/AdminSubmissionList";
import { demoReviews } from "@/components/admin/demo";
vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh: vi.fn(), replace: vi.fn() }),
  usePathname: () => "/admin/solicitudes",
}));
test("demo login never asks for a password", () => {
  render(<AdminLogin mock />);
  expect(document.querySelector('input[type="password"]')).toBeNull();
  expect(screen.getByRole("link", { name: /Explorar demo/ })).toBeTruthy();
});
test("failed login shows an error and clears the password", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => new Response("", { status: 401 })),
  );
  render(<AdminLogin mock={false} />);
  const field = screen.getByLabelText("Contraseña") as HTMLInputElement;
  fireEvent.change(field, { target: { value: "test" } });
  fireEvent.submit(field.closest("form")!);
  expect(await screen.findByRole("alert")).toBeTruthy();
  expect(field.value).toBe("");
});
test("demo permits a decision without sending it", async () => {
  const fetcher = vi.fn();
  vi.stubGlobal("fetch", fetcher);
  render(
    <AdminSubmissionList
      mock
      data={demoReviews("pending", 1)}
      filter="pending"
    />,
  );
  fireEvent.click(screen.getAllByText("Ver detalle")[0]);
  fireEvent.click(screen.getAllByText("Aprobar")[0]);
  expect(await screen.findByRole("status")).toBeTruthy();
  expect(fetcher).not.toHaveBeenCalled();
});
