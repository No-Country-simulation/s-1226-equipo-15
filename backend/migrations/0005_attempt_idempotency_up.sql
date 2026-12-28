-- CAT-33 · migrate:up
ALTER TABLE attempts ADD COLUMN IF NOT EXISTS idempotency_key varchar(100);
CREATE UNIQUE INDEX IF NOT EXISTS uq_attempts_student_idempotency
  ON attempts (student_id, idempotency_key)
  WHERE idempotency_key IS NOT NULL;