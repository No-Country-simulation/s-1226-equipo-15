# Revisión de índices con EXPLAIN

PostgreSQL 16, datos sintéticos: 1.000 usuarios, 30 temas, 300.000 intentos y
50.000 elementos del plan, tras `VACUUM ANALYZE`. Los tiempos son locales y no
representan staging.

| Consulta | Índice usado | Acceso | Ejecución |
|---|---|---|---|
| Dominio por tema | ix_quiz_attempts_user_topic_date | Index Only Scan | 0,34 ms |
| Temas más débiles | ix_quiz_attempts_user_topic_date | Index Only Scan | 0,25 ms |
| Evolución semanal | ix_quiz_attempts_user_date | Index Only Scan | 0,13 ms |
| Intentos por día | ix_quiz_attempts_user_date | Index Only Scan | 0,10 ms |
| Plan activo | ix_study_plan_items_user_status_date | Bitmap Index Scan | 0,18 ms |

El `Seq Scan` sobre `topics` es esperable (30 filas). `ix_study_plan_items_topic`
cubre la clave foránea y ninguna de estas consultas lo usa.

Reproducir, sobre una base vacía terminada en `_explain`:
`alembic upgrade head && python -m scripts.explain_queries`

## Dominio por tema

```
Sort  (cost=37.31..37.39 rows=30 width=63) (actual time=0.299..0.302 rows=30 loops=1)
  Sort Key: t.name, quiz_attempts.topic_id
  Sort Method: quicksort  Memory: 26kB
  Buffers: shared hit=10
  ->  Hash Join  (cost=2.10..36.58 rows=30 width=63) (actual time=0.068..0.281 rows=30 loops=1)
        Hash Cond: (quiz_attempts.topic_id = t.id)
        Buffers: shared hit=10
        ->  GroupAggregate  (cost=0.42..34.81 rows=30 width=56) (actual time=0.047..0.253 rows=30 loops=1)
              Group Key: quiz_attempts.topic_id
              Buffers: shared hit=9
              ->  WindowAgg  (cost=0.42..27.63 rows=299 width=36) (actual time=0.024..0.174 rows=300 loops=1)
                    Buffers: shared hit=9
                    ->  Index Only Scan using ix_quiz_attempts_user_topic_date on quiz_attempts  (cost=0.42..21.66 rows=299 width=28) (actual time=0.018..0.063 rows=300 loops=1)
                          Index Cond: (user_id = '42'::smallint)
                          Heap Fetches: 0
                          Buffers: shared hit=9
        ->  Hash  (cost=1.30..1.30 rows=30 width=15) (actual time=0.015..0.016 rows=30 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 10kB
              Buffers: shared hit=1
              ->  Seq Scan on topics t  (cost=0.00..1.30 rows=30 width=15) (actual time=0.004..0.007 rows=30 loops=1)
                    Buffers: shared hit=1
Planning:
  Buffers: shared hit=102
Planning Time: 0.365 ms
Execution Time: 0.338 ms
```

## Temas más débiles

```
Limit  (cost=36.97..36.97 rows=3 width=63) (actual time=0.225..0.227 rows=3 loops=1)
  Buffers: shared hit=7
  ->  Sort  (cost=36.97..37.04 rows=30 width=63) (actual time=0.224..0.225 rows=3 loops=1)
        Sort Key: (round(avg(quiz_attempts.score) FILTER (WHERE ((row_number() OVER (?)) <= '5'::smallint)), 1)), (count(*)) DESC, quiz_attempts.topic_id
        Sort Method: top-N heapsort  Memory: 25kB
        Buffers: shared hit=7
        ->  Hash Join  (cost=2.10..36.58 rows=30 width=63) (actual time=0.044..0.211 rows=30 loops=1)
              Hash Cond: (quiz_attempts.topic_id = t.id)
              Buffers: shared hit=7
              ->  GroupAggregate  (cost=0.42..34.81 rows=30 width=56) (actual time=0.030..0.191 rows=30 loops=1)
                    Group Key: quiz_attempts.topic_id
                    Buffers: shared hit=6
                    ->  WindowAgg  (cost=0.42..27.63 rows=299 width=36) (actual time=0.015..0.131 rows=300 loops=1)
                          Buffers: shared hit=6
                          ->  Index Only Scan using ix_quiz_attempts_user_topic_date on quiz_attempts  (cost=0.42..21.66 rows=299 width=28) (actual time=0.012..0.047 rows=300 loops=1)
                                Index Cond: (user_id = '42'::smallint)
                                Heap Fetches: 0
                                Buffers: shared hit=6
              ->  Hash  (cost=1.30..1.30 rows=30 width=15) (actual time=0.011..0.011 rows=30 loops=1)
                    Buckets: 1024  Batches: 1  Memory Usage: 10kB
                    Buffers: shared hit=1
                    ->  Seq Scan on topics t  (cost=0.00..1.30 rows=30 width=15) (actual time=0.003..0.006 rows=30 loops=1)
                          Buffers: shared hit=1
Planning:
  Buffers: shared hit=6
Planning Time: 0.178 ms
Execution Time: 0.254 ms
```

## Evolución semanal

```
Sort  (cost=13.44..13.46 rows=6 width=44) (actual time=0.097..0.099 rows=6 loops=1)
  Sort Key: ((bounds.this_week - (7 * n.n)))
  Sort Method: quicksort  Memory: 25kB
  Buffers: shared hit=4
  CTE bounds
    ->  Result  (cost=0.00..0.01 rows=1 width=4) (actual time=0.001..0.001 rows=1 loops=1)
  ->  Hash Right Join  (cost=9.42..13.35 rows=6 width=44) (actual time=0.087..0.095 rows=6 loops=1)
        Hash Cond: (((date_trunc('week'::text, (quiz_attempts.created_at AT TIME ZONE 'America/Argentina/Buenos_Aires'::text)))::date) = (bounds.this_week - (7 * n.n)))
        Buffers: shared hit=4
        ->  HashAggregate  (cost=9.20..11.45 rows=100 width=44) (actual time=0.072..0.076 rows=6 loops=1)
              Group Key: (date_trunc('week'::text, (quiz_attempts.created_at AT TIME ZONE 'America/Argentina/Buenos_Aires'::text)))::date
              Batches: 1  Memory Usage: 24kB
              Buffers: shared hit=4
              ->  Nested Loop  (cost=0.43..8.45 rows=100 width=8) (actual time=0.016..0.052 rows=73 loops=1)
                    Buffers: shared hit=4
                    ->  CTE Scan on bounds bounds_1  (cost=0.00..0.02 rows=1 width=4) (actual time=0.000..0.000 rows=1 loops=1)
                    ->  Index Only Scan using ix_quiz_attempts_user_date on quiz_attempts  (cost=0.43..6.68 rows=100 width=12) (actual time=0.010..0.016 rows=73 loops=1)
                          Index Cond: ((user_id = '42'::smallint) AND (created_at >= (((bounds_1.this_week - 35))::timestamp without time zone AT TIME ZONE 'America/Argentina/Buenos_Aires'::text)) AND (created_at < '2027-01-09 03:00:00+00'::timestamp with time zone))
                          Heap Fetches: 0
                          Buffers: shared hit=4
        ->  Hash  (cost=0.14..0.14 rows=6 width=8) (actual time=0.012..0.012 rows=6 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 9kB
              ->  Nested Loop  (cost=0.00..0.14 rows=6 width=8) (actual time=0.007..0.009 rows=6 loops=1)
                    ->  CTE Scan on bounds  (cost=0.00..0.02 rows=1 width=4) (actual time=0.002..0.003 rows=1 loops=1)
                    ->  Function Scan on generate_series n  (cost=0.00..0.06 rows=6 width=4) (actual time=0.004..0.004 rows=6 loops=1)
Planning:
  Buffers: shared hit=14
Planning Time: 0.446 ms
Execution Time: 0.133 ms
```

## Intentos por día

```
Sort  (cost=9.06..9.14 rows=30 width=12) (actual time=0.067..0.070 rows=30 loops=1)
  Sort Key: (('2027-01-08'::date - n.n))
  Sort Method: quicksort  Memory: 26kB
  Buffers: shared hit=4
  ->  Hash Left Join  (cost=7.86..8.32 rows=30 width=12) (actual time=0.053..0.061 rows=30 loops=1)
        Hash Cond: (('2027-01-08'::date - n.n) = c.day)
        Buffers: shared hit=4
        ->  Function Scan on generate_series n  (cost=0.00..0.30 rows=30 width=4) (actual time=0.004..0.006 rows=30 loops=1)
        ->  Hash  (cost=7.24..7.24 rows=49 width=12) (actual time=0.045..0.046 rows=11 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 9kB
              Buffers: shared hit=4
              ->  Subquery Scan on c  (cost=6.01..7.24 rows=49 width=12) (actual time=0.040..0.043 rows=11 loops=1)
                    Buffers: shared hit=4
                    ->  HashAggregate  (cost=6.01..6.75 rows=49 width=12) (actual time=0.040..0.041 rows=11 loops=1)
                          Group Key: ((quiz_attempts.created_at AT TIME ZONE 'America/Argentina/Buenos_Aires'::text))::date
                          Batches: 1  Memory Usage: 24kB
                          Buffers: shared hit=4
                          ->  Index Only Scan using ix_quiz_attempts_user_date on quiz_attempts  (cost=0.42..5.77 rows=49 width=4) (actual time=0.011..0.029 rows=52 loops=1)
                                Index Cond: ((user_id = '42'::smallint) AND (created_at >= '2026-12-10 03:00:00+00'::timestamp with time zone) AND (created_at < '2027-01-09 03:00:00+00'::timestamp with time zone))
                                Heap Fetches: 0
                                Buffers: shared hit=4
Planning:
  Buffers: shared hit=3
Planning Time: 0.141 ms
Execution Time: 0.095 ms
```

## Plan activo

```
Sort  (cost=79.69..79.74 rows=20 width=44) (actual time=0.069..0.072 rows=20 loops=1)
  Sort Key: i.scheduled_for, i.id
  Sort Method: quicksort  Memory: 26kB
  Buffers: shared hit=27
  ->  Hash Join  (cost=10.71..79.26 rows=20 width=44) (actual time=0.033..0.061 rows=20 loops=1)
        Hash Cond: (i.topic_id = t.id)
        Buffers: shared hit=27
        ->  Bitmap Heap Scan on study_plan_items i  (cost=9.04..77.52 rows=20 width=37) (actual time=0.017..0.041 rows=20 loops=1)
              Recheck Cond: ((user_id = '42'::smallint) AND (status = ANY ('{pending,in_progress}'::text[])))
              Heap Blocks: exact=20
              Buffers: shared hit=26
              ->  Bitmap Index Scan on ix_study_plan_items_user_status_date  (cost=0.00..9.03 rows=20 width=0) (actual time=0.012..0.012 rows=20 loops=1)
                    Index Cond: ((user_id = '42'::smallint) AND (status = ANY ('{pending,in_progress}'::text[])))
                    Buffers: shared hit=6
        ->  Hash  (cost=1.30..1.30 rows=30 width=15) (actual time=0.011..0.012 rows=30 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 10kB
              Buffers: shared hit=1
              ->  Seq Scan on topics t  (cost=0.00..1.30 rows=30 width=15) (actual time=0.003..0.006 rows=30 loops=1)
                    Buffers: shared hit=1
Planning:
  Buffers: shared hit=54
Planning Time: 0.212 ms
Execution Time: 0.181 ms
```
