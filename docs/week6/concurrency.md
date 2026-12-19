# Calling from two registrar counters

Two staff members can both see ticket 3 first for Enrollment Concern. Each POST selects the oldest available waiting row inside its transaction, locks it, records the call and commits. The service ID comes from the form. The page preview can be stale, so the server chooses the actual ticket. Ordering uses creation time then ID. A locked ticket can be skipped even if its owner eventually rolls back.

## Two psql sessions

Two independent psql processes connected to the same isolated PostgreSQL 17 database with waiting tickets 3 and 6. Both ran the SELECT below inside BEGIN. These are their returned IDs and the observed wait events. Neither session updated status in this exercise.

```text
BEGIN;
SELECT id FROM tickets WHERE service_id = 1 AND status = 'waiting' ORDER BY created_at, id LIMIT 1 FOR UPDATE;
A returned 3
B before A committed (pg_stat_activity)
 wait_event_type |  wait_event   
-----------------+---------------
 Lock            | transactionid
(1 row)


B returned 3 after A committed
COMMIT;

BEGIN;
SELECT id FROM tickets WHERE service_id = 1 AND status = 'waiting' ORDER BY created_at, id LIMIT 1 FOR UPDATE SKIP LOCKED;
A returned 3
B before A committed (pg_stat_activity)
 wait_event_type | wait_event 
-----------------+------------
 Client          | ClientRead
(1 row)


B returned 6 while A held its lock
COMMIT;
```

The first case blocks until A commits, then B still sees 3 because A only read. The second case returns 6 immediately. Two parallel Flask POST requests to /staff/call-next then actually called distinct tickets 3 and 6.

## Another race

Two tabs can submit the same registrar join. The unique email and student ID rules protect concurrent account creation. The partial unique index on user and service rejects duplicate waiting or called tickets for an existing student. A failed insert rolls back. These constraints protect rows that may not exist yet, where locking a pre-existing ticket is insufficient.
