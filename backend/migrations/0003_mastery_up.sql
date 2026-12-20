-- CAT-26 · migrate:up
-- Nota: D10 usa `student_id` (no `user_id`). D14 fija nivel 0–1.
CREATE TABLE IF NOT EXISTS mastery (
  student_id uuid NOT NULL REFERENCES students (id) ON DELETE CASCADE,
  topic_id uuid NOT NULL REFERENCES topics (id) ON DELETE CASCADE,
  level numeric(5,4) NOT NULL DEFAULT 0 CHECK (level >= 0 AND level <= 1),
  attempts_count integer NOT NULL DEFAULT 0 CHECK (attempts_count >= 0),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (student_id, topic_id)
);

CREATE INDEX IF NOT EXISTS ix_mastery_student_id ON mastery (student_id);