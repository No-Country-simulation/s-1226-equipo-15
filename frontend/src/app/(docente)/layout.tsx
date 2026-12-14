import type { ReactNode } from "react";
import { RoleShell } from "@/components/layout/role-shell";

export default function TeacherLayout({ children }: { children: ReactNode }) {
  return <RoleShell role="docente">{children}</RoleShell>;
}
