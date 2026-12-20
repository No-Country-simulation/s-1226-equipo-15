-- CAT-20 · migrate:down
-- La extensión vector pertenece a CAT-15: no se elimina aquí.
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS sessions;
DROP TABLE IF EXISTS content_chunks;
DROP TABLE IF EXISTS resources;
DROP TABLE IF EXISTS topics;
DROP TABLE IF EXISTS courses;