import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MasteryBar } from "./components/MasteryBar";
import { ProfilePage } from "./pages/ProfilePage";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const ok = (topics: unknown[]) => ({ ok: true, json: async () => ({ student_id: "s1", topics }) });
const stub = (impl: () => Promise<unknown>) => vi.stubGlobal("fetch", vi.fn(impl));

describe("MasteryBar", () => {
  it.each([[0, 0], [1, 100], [0.456, 46], [-0.2, 0], [1.7, 100], [NaN, 0]])("%s -> %s%%", (v, pct) => {
    render(<MasteryBar value={v} label="SQL" />);
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe(String(pct));
  });
});

describe("ProfilePage", () => {
  it("cargando", () => {
    stub(() => new Promise(() => {}));
    render(<ProfilePage studentId="s1" />);
    expect(screen.getByRole("status")).toBeTruthy();
  });
  it("perfil vacío", async () => {
    stub(async () => ok([]));
    render(<ProfilePage studentId="s1" />);
    expect(await screen.findByText(/Todavía no hay datos/)).toBeTruthy();
  });
  it("error y reintento", async () => {
    stub(async () => ({ ok: false, status: 500 }));
    render(<ProfilePage studentId="s1" />);
    await screen.findByRole("alert");
    stub(async () => ok([]));
    fireEvent.click(screen.getByText("Reintentar"));
    expect(await screen.findByText(/Todavía no hay datos/)).toBeTruthy();
  });
  it("temas y errores recurrentes", async () => {
    stub(async () => ok([{ topic_id: "t1", name: "SQL", mastery: 0.5, recurring_errors: [{ description: "Confunde JOIN", count: 3 }] }]));
    render(<ProfilePage studentId="s1" />);
    expect(await screen.findByText("1 error recurrente")).toBeTruthy();
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("50");
  });
});
