-- CAT-30 · migrate:up
-- Alineado con D10 (`student_id`) y D14 (`score` 0–10; mastery.level = score / 10).
CREATE TABLE IF NOT EXISTS rubrics (
  id uuid PRIMARY KEY,
  criteria jsonb NOT NULL CHECK (jsonb_typeof(criteria) = 'array'),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS questions (
  id uuid PRIMARY KEY,
  topic_id uuid NOT NULL REFERENCES topics (id) ON DELETE CASCADE,
  rubric_id uuid NOT NULL REFERENCES rubrics (id) ON DELETE RESTRICT,
  type varchar(30) NOT NULL CHECK (type IN ('multiple_choice', 'short_answer')),
  prompt text NOT NULL,
  difficulty varchar(20) CHECK (difficulty IN ('facil', 'media', 'dificil')),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_questions_topic_id ON questions (topic_id);
CREATE INDEX IF NOT EXISTS ix_questions_rubric_id ON questions (rubric_id);

CREATE TABLE IF NOT EXISTS attempts (
  id uuid PRIMARY KEY,
  student_id uuid NOT NULL REFERENCES students (id) ON DELETE CASCADE,
  topic_id uuid NOT NULL REFERENCES topics (id) ON DELETE CASCADE,
  question_id uuid NOT NULL REFERENCES questions (id) ON DELETE RESTRICT,
  session_id uuid NOT NULL REFERENCES sessions (id) ON DELETE CASCADE,
  answer text NOT NULL,
  score numeric(5,2) NOT NULL CHECK (score >= 0 AND score <= 10),
  feedback text,
  rubric_result jsonb NOT NULL,
  error_type varchar(80),
  status varchar(20) NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending', 'reviewed')),
  reviewed_by uuid,
  reviewed_score numeric(5,2)
    CHECK (reviewed_score IS NULL OR (reviewed_score >= 0 AND reviewed_score <= 10)),
  reviewed_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_attempts_student_topic
  ON attempts (student_id, topic_id, created_at DESC);
CREATE INDEX IF NOT EXISTS ix_attempts_question_id ON attempts (question_id);
CREATE INDEX IF NOT EXISTS ix_attempts_session_id ON attempts (session_id);