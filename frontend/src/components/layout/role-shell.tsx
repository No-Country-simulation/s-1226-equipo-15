import type { ReactNode } from "react";
import { Navbar } from "@/components/layout/navbar";
import { Sidebar } from "@/components/layout/sidebar";

export interface RoleShellProps {
  role: "estudiante" | "docente";
  children: ReactNode;
}

export function RoleShell({ role, children }: RoleShellProps) {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar role={role} />
      <div className="flex flex-1 flex-col md:flex-row">
        <Sidebar role={role} className="hidden md:block" />
        <main className="flex-1 p-6">{children}</main>
      </div>
    </div>
  );
}
