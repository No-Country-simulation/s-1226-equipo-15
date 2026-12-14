import type { ReactNode } from "react";
import { Navbar } from "@/components/layout/navbar";

export default function LandingLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar role="landing" />
      <main className="flex-1">{children}</main>
    </div>
  );
}
