// Contrato asumido de GET /students/{id}/profile. Alinear con el backend
// (idealmente, generar estos tipos desde su OpenAPI).
export interface RecurringError { description: string; count: number }
export interface TopicMastery {
  topic_id: string;
  name: string;
  mastery: number; // 0..1
  recurring_errors: RecurringError[];
}
export interface StudentProfile { student_id: string; topics: TopicMastery[] }

export class ApiError extends Error {
  constructor(public status: number) { super(`HTTP ${status}`); }
}

export async function getStudentProfile(id: string, signal?: AbortSignal, baseUrl = ""): Promise<StudentProfile> {
  const res = await fetch(`${baseUrl}/students/${encodeURIComponent(id)}/profile`, { signal });
  if (!res.ok) throw new ApiError(res.status);
  return (await res.json()) as StudentProfile;
}
