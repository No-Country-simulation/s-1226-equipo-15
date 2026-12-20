-- CAT-20 · migrate:up
-- Requiere CAT-39 (institutions y students) y crea `resources` (D16)
-- en su versión mínima junto con el resto de tablas de CAT-20.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS courses (
  id uuid PRIMARY KEY,
  institution_id uuid NOT NULL REFERENCES institutions (id),
  title varchar(200) NOT NULL,
  description text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS topics (
  id uuid PRIMARY KEY,
  course_id uuid NOT NULL REFERENCES courses (id),
  parent_topic_id uuid REFERENCES topics (id),
  title varchar(200) NOT NULL,
  position integer NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS resources (
  id uuid PRIMARY KEY,
  institution_id uuid NOT NULL REFERENCES institutions (id),
  topic_id uuid NOT NULL REFERENCES topics (id),
  teacher_id uuid,
  group_id uuid,
  title varchar(200) NOT NULL,
  kind varchar(20) NOT NULL,
  file_name varchar(255),
  file_type varchar(20),
  size_bytes bigint,
  storage_uri varchar(500),
  visible_to_students boolean NOT NULL DEFAULT false,
  status varchar(20) NOT NULL DEFAULT 'uploaded',
  chunk_count integer NOT NULL DEFAULT 0,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_resources_topic_id ON resources (topic_id);

CREATE TABLE IF NOT EXISTS content_chunks (
  id uuid PRIMARY KEY,
  topic_id uuid NOT NULL REFERENCES topics (id),
  resource_id uuid REFERENCES resources (id),
  text text NOT NULL,
  embedding vector(1536) NOT NULL,
  source_ref varchar(500),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_content_chunks_topic_id ON content_chunks (topic_id);
CREATE INDEX IF NOT EXISTS ix_content_chunks_resource_id ON content_chunks (resource_id);
CREATE INDEX IF NOT EXISTS ix_content_chunks_embedding_hnsw
  ON content_chunks USING hnsw (embedding vector_cosine_ops);

CREATE TABLE IF NOT EXISTS sessions (
  id uuid PRIMARY KEY,
  student_id uuid NOT NULL REFERENCES students (id),
  course_id uuid NOT NULL REFERENCES courses (id),
  topic_id uuid REFERENCES topics (id),
  started_at timestamptz NOT NULL DEFAULT now(),
  ended_at timestamptz,
  status varchar(20) NOT NULL DEFAULT 'active',
  end_reason varchar(30),
  last_activity_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_sessions_student_id ON sessions (student_id);
CREATE INDEX IF NOT EXISTS ix_sessions_status ON sessions (status);

CREATE TABLE IF NOT EXISTS messages (
  id uuid PRIMARY KEY,
  session_id uuid NOT NULL REFERENCES sessions (id),
  role varchar(20) NOT NULL CHECK (role IN ('user', 'assistant')),
  content text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_messages_session_id ON messages (session_id);