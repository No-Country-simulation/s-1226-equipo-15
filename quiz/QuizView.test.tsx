import "@testing-library/jest-dom/vitest";
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { mockApi, QuizApi } from "./api";
import { QuizView } from "./QuizView";

afterEach(cleanup);

function setup(overrides: Partial<QuizApi> = {}) {
  const api = { ...mockApi(0), ...overrides };
  render(<QuizView api={api} studentId="s1" />);
  return userEvent.setup();
}
const click = (user: ReturnType<typeof userEvent.setup>, name: string) =>
  user.click(screen.getByRole("button", { name }));

describe("QuizView", () => {
  it("muestra el estado de carga", () => {
    setup({ createQuiz: () => new Promise(() => {}) });
    expect(screen.getByRole("status")).toHaveTextContent("Generando");
  });

  it("permite reintentar si falla la generación", async () => {
    const createQuiz = vi.fn(mockApi(0).createQuiz)
      .mockRejectedValueOnce(new Error("x"));
    const user = setup({ createQuiz });
    await screen.findByRole("alert");
    await click(user, "Reintentar");
    expect(await screen.findByText(/Pregunta 1 de 2/)).toBeInTheDocument();
  });

  it("evita el doble envío mientras corrige", async () => {
    const submitAttempt = vi.fn<QuizApi["submitAttempt"]>(() => new Promise(() => {}));
    const user = setup({ submitAttempt });
    await user.click(await screen.findByLabelText("3/4"));
    await user.dblClick(screen.getByRole("button", { name: "Enviar respuesta" }));
    expect(submitAttempt).toHaveBeenCalledTimes(1);
    expect(screen.getByRole("status")).toHaveTextContent("Corrigiendo");
  });

  it("conserva la respuesta y el attemptId al reintentar", async () => {
    const submitAttempt = vi.fn(mockApi(0).submitAttempt)
      .mockRejectedValueOnce(new Error("x"));
    const user = setup({ submitAttempt });
    await user.click(await screen.findByLabelText("3/4"));
    await click(user, "Enviar respuesta");
    await screen.findByRole("alert");
    expect(screen.getByLabelText("3/4")).toBeChecked();
    await click(user, "Reintentar envío");
    await screen.findByText("Puntaje: 100%");
    expect(submitAttempt.mock.calls[1][0].attemptId)
      .toBe(submitAttempt.mock.calls[0][0].attemptId);
  });

  it("recorre el quiz con teclado hasta el resumen", async () => {
    const user = setup();
    await screen.findByText("¿Cuánto es 1/2 + 1/4?");
    await user.tab(); // primera opción
    await user.keyboard("[ArrowDown]"); // selecciona 3/4
    await user.tab();
    await user.keyboard("{Enter}");
    expect(await screen.findByText("Puntaje: 100%")).toHaveFocus();
    expect(screen.getByText("Explicación por criterio")).toBeInTheDocument();
    await click(user, "Siguiente pregunta");
    await user.type(screen.getByLabelText("Escribe tu respuesta"), "Partes iguales");
    await click(user, "Enviar respuesta");
    expect(await screen.findByText("Fracciones equivalentes")).toBeInTheDocument();
    await click(user, "Ver resumen");
    expect(screen.getByText("Quiz terminado")).toBeInTheDocument();
    expect(screen.getByText("Puntaje promedio: 75%")).toBeInTheDocument();
    expect(screen.getByRole("listitem"))
      .toHaveTextContent("Fracciones: de 40% a 55% (+15 puntos)");
  });
});
