-- CAT-39 · migrate:up
-- Idempotente: institutions y students pueden ya existir (CAT-15).
-- Este incremento es dueño únicamente de institution_api_keys.

CREATE TABLE IF NOT EXISTS institutions (
  id uuid PRIMARY KEY,
  name varchar(200) NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS students (
  id uuid PRIMARY KEY,
  institution_id uuid NOT NULL REFERENCES institutions (id),
  student_code varchar(50) NOT NULL,
  name varchar(200) NOT NULL,
  email varchar(320) NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT uq_students_institution_code UNIQUE (institution_id, student_code),
  CONSTRAINT uq_students_institution_email UNIQUE (institution_id, email)
);

CREATE INDEX IF NOT EXISTS ix_students_institution_id ON students (institution_id);

CREATE TABLE IF NOT EXISTS institution_api_keys (
  id uuid PRIMARY KEY,
  institution_id uuid NOT NULL REFERENCES institutions (id),
  key_prefix varchar(12) NOT NULL,
  key_hash varchar(64) NOT NULL UNIQUE,
  active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_institution_api_keys_key_prefix
  ON institution_api_keys (key_prefix);
CREATE INDEX IF NOT EXISTS ix_institution_api_keys_institution_id
  ON institution_api_keys (institution_id);