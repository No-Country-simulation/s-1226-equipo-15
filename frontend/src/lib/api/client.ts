export interface ApiErrorDetail {
  [key: string]: unknown;
}

export interface BackendErrorEnvelope {
  error?: {
    code?: string;
    message?: string;
    request_id?: string | null;
    details?: ApiErrorDetail[] | null;
  };
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId: string | null;
  readonly details: ApiErrorDetail[] | null;

  constructor(
    message: string,
    options: {
      status: number;
      code?: string;
      requestId?: string | null;
      details?: ApiErrorDetail[] | null;
      cause?: unknown;
    }
  ) {
    super(message, options.cause ? { cause: options.cause } : undefined);
    this.name = "ApiError";
    this.status = options.status;
    this.code = options.code ?? "api_error";
    this.requestId = options.requestId ?? null;
    this.details = options.details ?? null;
  }
}

export interface ApiClientOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
  baseUrl?: string;
}

function resolveBaseUrl(override?: string): string {
  const raw = override ?? process.env.NEXT_PUBLIC_API_URL ?? "";
  return raw.replace(/\/+$/, "");
}

function buildUrl(path: string, baseUrl: string): string {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return baseUrl ? `${baseUrl}${normalizedPath}` : normalizedPath;
}

async function parseErrorBody(response: Response): Promise<BackendErrorEnvelope | null> {
  try {
    const data: unknown = await response.json();
    if (typeof data === "object" && data !== null) {
      return data as BackendErrorEnvelope;
    }
    return null;
  } catch {
    return null;
  }
}

/**
 * Cliente HTTP tipado para consumir la API REST del backend.
 */
export async function apiClient<T>(
  path: string,
  options: ApiClientOptions = {}
): Promise<T> {
  const { body, headers, baseUrl, ...rest } = options;
  const resolvedBaseUrl = resolveBaseUrl(baseUrl);
  const url = buildUrl(path, resolvedBaseUrl);

  const mergedHeaders = new Headers(headers);
  const hasJsonBody =
    body !== undefined &&
    body !== null &&
    !(body instanceof FormData) &&
    typeof body !== "string";

  if (hasJsonBody && !mergedHeaders.has("Content-Type")) {
    mergedHeaders.set("Content-Type", "application/json");
  }

  const serializedBody: BodyInit | undefined =
    body === undefined || body === null
      ? undefined
      : body instanceof FormData || typeof body === "string"
        ? body
        : JSON.stringify(body);

  let response: Response;
  try {
    response = await fetch(url, {
      ...rest,
      headers: mergedHeaders,
      body: serializedBody,
    });
  } catch (error) {
    throw new ApiError("No se pudo conectar con el servidor.", {
      status: 0,
      code: "network_error",
      cause: error,
    });
  }

  if (!response.ok) {
    const envelope = await parseErrorBody(response);
    const err = envelope?.error;
    throw new ApiError(
      err?.message ?? `Error HTTP ${response.status}`,
      {
        status: response.status,
        code: err?.code ?? "http_error",
        requestId: err?.request_id ?? null,
        details: err?.details ?? null,
      }
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}
