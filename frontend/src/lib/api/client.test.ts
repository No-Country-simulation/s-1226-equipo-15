import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiClient } from "@/lib/api/client";

describe("apiClient", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("realiza peticiones JSON exitosas", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: "ok" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      })
    );
    vi.stubGlobal("fetch", mockFetch);

    const data = await apiClient<{ status: string }>("/health", {
      baseUrl: "http://localhost:8000",
    });

    expect(data).toEqual({ status: "ok" });
    expect(mockFetch).toHaveBeenCalledWith(
      "http://localhost:8000/health",
      expect.objectContaining({ headers: expect.any(Headers) })
    );
  });

  it("lanza ApiError con el formato de error del backend", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          error: {
            code: "not_found",
            message: "Recurso no encontrado",
            request_id: "req-123",
            details: [{ field: "id" }],
          },
        }),
        { status: 404, headers: { "Content-Type": "application/json" } }
      )
    );
    vi.stubGlobal("fetch", mockFetch);

    await expect(
      apiClient("/topics/999", { baseUrl: "http://localhost:8000" })
    ).rejects.toMatchObject({
      name: "ApiError",
      status: 404,
      code: "not_found",
      message: "Recurso no encontrado",
      requestId: "req-123",
      details: [{ field: "id" }],
    });
  });

  it("envuelve errores de red en ApiError con status 0", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));

    try {
      await apiClient("/health", { baseUrl: "http://localhost:8000" });
      expect.unreachable("Debió lanzar ApiError");
    } catch (error) {
      expect(error).toBeInstanceOf(ApiError);
      expect((error as ApiError).status).toBe(0);
      expect((error as ApiError).code).toBe("network_error");
    }
  });
});
