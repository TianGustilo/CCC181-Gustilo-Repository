# Measuring the waiting queue

PostgreSQL 17, isolated database, 50 synthetic students, three services and 200,000 visits. The existing unique index permits only one active row per student and service. Each of the first 150 rows uses a distinct pair. The rest simulate closed visits across 90 days.

```sql
INSERT INTO users (name,email,student_id)
SELECT 'Student '||i, 'student'||i||'@example.org', 'PERF-'||i FROM generate_series(1,50) i;
INSERT INTO tickets (user_id,service_id,status,created_at)
SELECT (n-1)%50+1, (n-1)%3+1,
       CASE WHEN n<=150 THEN 'waiting'
            WHEN n%10=0 THEN 'left' WHEN n%10=1 THEN 'no-show' ELSE 'served' END,
       now() - CASE WHEN n<=150 THEN n * interval '1 minute'
                    ELSE random()*interval '90 days' END
FROM generate_series(1,200000) n;
ANALYZE tickets;

EXPLAIN ANALYZE
SELECT id FROM tickets
WHERE service_id = 2 AND status = 'waiting'
ORDER BY created_at, id;
```

## Before revision 235dbe2942e7

```text
QUERY PLAN
-----------------------------------------------------------------------------------------------------------------------------------------------
 Sort  (cost=228.49..228.66 rows=65 width=12) (actual time=0.507..0.510 rows=50 loops=1)
   Sort Key: created_at, id
   Sort Method: quicksort  Memory: 26kB
   ->  Bitmap Heap Scan on tickets  (cost=9.61..226.54 rows=65 width=12) (actual time=0.431..0.441 rows=50 loops=1)
         Recheck Cond: ((service_id = 2) AND ((status)::text = ANY ('{waiting,called}'::text[])))
         Filter: ((status)::text = 'waiting'::text)
         Heap Blocks: exact=2
         ->  Bitmap Index Scan on uq_tickets_active_user_service  (cost=0.00..9.59 rows=65 width=0) (actual time=0.414..0.415 rows=50 loops=1)
               Index Cond: (service_id = 2)
 Planning Time: 0.700 ms
 Execution Time: 0.533 ms
(11 rows)
```

## After the migration

```text
QUERY PLAN
------------------------------------------------------------------------------------------------------------------------------------
 Index Only Scan using ix_tickets_waiting on tickets  (cost=0.14..4.92 rows=44 width=12) (actual time=0.153..0.157 rows=50 loops=1)
   Index Cond: (service_id = 2)
   Heap Fetches: 0
 Planning Time: 2.533 ms
 Execution Time: 0.200 ms
(5 rows)
```

The existing active-ticket index supported a bitmap scan followed by a sort. The partial index on (service_id, created_at, id) contains only waiting tickets, covers the selected ID and supplies the requested order. Both plans returned 50 rows. Execution fell from 0.533 to 0.200 ms in these runs. Planning took longer on the second run, so this single comparison cannot establish lower total latency under load.

The same migration indexes ticket user IDs for lookups and creation times for report ranges. The original uniqueness constraint remains in place.

A fresh empty database rebuilt through all four migrations and the seed command. PostgreSQL listed all three new indexes, the primary key and the original active-ticket index. The service count was three.
