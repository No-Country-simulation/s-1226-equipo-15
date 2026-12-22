import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

export interface StickyStackSectionProps {
  index: number;
  children: ReactNode;
  className?: string;
}

const STACK_Z_INDEX: Record<number, string> = {
  0: "z-[1]",
  1: "z-[2]",
  2: "z-[3]",
  3: "z-[4]",
  4: "z-[5]",
  5: "z-[6]",
  6: "z-[7]",
  7: "z-[8]",
  8: "z-[9]",
};

export function StickyStackSection({
  index,
  children,
  className,
}: StickyStackSectionProps) {
  return (
    <div
      className={cn(
        "relative scroll-mt-16 bg-surface-card md:sticky md:top-16",
        index > 0 && "shadow-[0_-10px_28px_rgba(18,18,23,0.07)]",
        STACK_Z_INDEX[index] ?? "z-[9]",
        className
      )}
    >
      {children}
    </div>
  );
}
