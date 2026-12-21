// Contrato ASUMIDO de GET /students/{id}/profile: ajustar al real.
export interface TopicMastery {
  topicId: string;
  topicName: string;
  mastery: number; // 0-100
  recurringErrors: { description: string; count: number }[];
}

export interface StudentProfile {
  studentId: string;
  topics: TopicMastery[];
}

export async function getStudentProfile(
  studentId: string,
  signal?: AbortSignal,
): Promise<StudentProfile> {
  const res = await fetch(`/students/${encodeURIComponent(studentId)}/profile`, { signal });
  if (!res.ok) throw new Error(`Error ${res.status} al obtener el perfil`);
  return (await res.json()) as StudentProfile;
}
