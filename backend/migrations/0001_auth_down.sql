-- CAT-39 · migrate:down
-- Solo se elimina lo que pertenece a este incremento. institutions y
-- students se dejan a CAT-15 para no destruir datos del esquema completo.

DROP TABLE IF EXISTS institution_api_keys;