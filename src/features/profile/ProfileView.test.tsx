// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { getStudentProfile } from "./api";
import { MasteryBar } from "./MasteryBar";
import { ProfileView } from "./ProfileView";

vi.mock("./api", () => ({ getStudentProfile: vi.fn() }));
const getProfile = vi.mocked(getStudentProfile);

beforeEach(() => { getProfile.mockReset(); });
afterEach(cleanup);

test.each([
  [-10, "0"],
  [0, "0"],
  [55.6, "56"],
  [100, "100"],
  [140, "100"],
  [NaN, "0"],
])("la barra con valor %s muestra %s", (value, expected) => {
  render(<MasteryBar label="Álgebra" value={value} />);
  expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe(expected);
});

test("estado cargando", () => {
  getProfile.mockReturnValue(new Promise(() => {}));
  render(<ProfileView studentId="1" />);
  expect(screen.getByRole("status").textContent).toContain("Cargando");
});

test("estado vacío", async () => {
  getProfile.mockResolvedValue({ studentId: "1", topics: [] });
  render(<ProfileView studentId="1" />);
  expect(await screen.findByText(/Todavía no hay datos/)).toBeTruthy();
});

test("error y reintento con datos", async () => {
  getProfile.mockRejectedValueOnce(new Error("500")).mockResolvedValue({
    studentId: "1",
    topics: [
      {
        topicId: "a",
        topicName: "Álgebra",
        mastery: 40,
        recurringErrors: [{ description: "Signos", count: 3 }],
      },
    ],
  });
  render(<ProfileView studentId="1" />);
  fireEvent.click(await screen.findByRole("button", { name: "Reintentar" }));
  expect(await screen.findByText("Álgebra")).toBeTruthy();
  expect(screen.getByText("Errores recurrentes: 1")).toBeTruthy();
});