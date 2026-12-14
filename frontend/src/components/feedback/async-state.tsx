import type { ReactNode } from "react";
import { ErrorMessage } from "@/components/feedback/error-message";
import { Spinner } from "@/components/feedback/spinner";

export type AsyncState<T> =
  | { status: "loading" }
  | { status: "empty" }
  | { status: "error"; error: Error | string }
  | { status: "success"; data: T };

export interface AsyncStateProps<T> {
  state: AsyncState<T>;
  children: (data: T) => ReactNode;
  loadingFallback?: ReactNode;
  emptyFallback?: ReactNode;
  emptyMessage?: string;
  onRetry?: () => void;
}

export function AsyncState<T>({
  state,
  children,
  loadingFallback,
  emptyFallback,
  emptyMessage = "No hay elementos para mostrar.",
  onRetry,
}: AsyncStateProps<T>) {
  switch (state.status) {
    case "loading":
      return (
        loadingFallback ?? (
          <div className="flex items-center justify-center py-8">
            <Spinner />
          </div>
        )
      );
    case "empty":
      return (
        emptyFallback ?? (
          <div className="rounded-xl border border-border bg-muted p-6 text-center text-sm text-muted-foreground">
            {emptyMessage}
          </div>
        )
      );
    case "error": {
      const message =
        typeof state.error === "string"
          ? state.error
          : state.error.message || "Error inesperado.";
      return <ErrorMessage message={message} onRetry={onRetry} />;
    }
    case "success":
      return <>{children(state.data)}</>;
  }
}
