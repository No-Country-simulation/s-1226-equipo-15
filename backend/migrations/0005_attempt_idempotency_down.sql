-- CAT-33 · migrate:down
DROP INDEX IF EXISTS uq_attempts_student_idempotency;
ALTER TABLE attempts DROP COLUMN IF EXISTS idempotency_key;