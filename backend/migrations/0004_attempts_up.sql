-- CAT-28 · migrate:up
-- Intentos mínimos para alimentar la detección de errores recurrentes (CAT-27).
CREATE TABLE IF NOT EXISTS attempts (
  id uuid PRIMARY KEY,
  student_id uuid NOT NULL REFERENCES students (id) ON DELETE CASCADE,
  topic_id uuid NOT NULL REFERENCES topics (id) ON DELETE CASCADE,
  session_id uuid REFERENCES sessions (id) ON DELETE SET NULL,
  answer text NOT NULL,
  score numeric(5,2) NOT NULL CHECK (score >= 0 AND score <= 10),
  error_type varchar(80),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_attempts_student_topic
  ON attempts (student_id, topic_id);