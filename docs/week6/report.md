# Week 6 · Virtual Registrar Queue System

## Title details

Tian Gustilo · 2023-0129 · CS3 · December 19, 2026

MSU-IIT University Registrar · [Issue #7](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/7) · [Week 6 pull request](https://github.com/TianGustilo/CCC181-Gustilo-Repository/pulls?q=head%3Afeature%2Fweek6-api)

## Plan

Jad needs his current place while away from the counter. Ms. Elena needs the next student, daily outcomes and a breakdown of students who left. The [plan](plan.md) connects those questions to the [requirements](../requirements.md) and [API](../api.md). The registrar-specific arrival resource uses the timestamp already stored on a ticket.

## Queries

### Dashboard and long waits · FR-08

The join reads the queue, student and service in one statement. A scalar subquery compares waiting time with the historical mean time to call. Before any calls, the mean is NULL and no badge appears. The separate service selector brings the page total to two SELECTs, down from seven in the [five-student measurement](queries.md).

![Joined dashboard with two long waits](screenshots/dashboard.png)

```sql
SELECT t.id, t.service_id, u.name AS person, s.name AS service,
           t.status, t.created_at, t.arrived_at,
           t.status = 'waiting' AND now() - t.created_at > (
               SELECT avg(called_at - created_at) FROM tickets WHERE called_at IS NOT NULL
           ) AS waiting_long
    FROM tickets t
    JOIN users u ON u.id = t.user_id
    JOIN services s ON s.id = t.service_id
    WHERE t.status IN ('waiting', 'called')
      AND (CAST(:service_id AS integer) IS NULL OR t.service_id = :service_id)
    ORDER BY t.created_at, t.id
```

### My Place · FR-02 and FR-11

The window ranks waiting rows within each service before the outer filter selects one ticket. ID breaks ties. A separate phone-width run showed 2 of 3 and refreshed to 1 of 2 after Call Next.

<img src="screenshots/position.png" alt="My Place showing the second of three students" width="350">

```sql
WITH line AS (
        SELECT id,
               row_number() OVER (PARTITION BY service_id ORDER BY created_at, id) AS position,
               count(*) OVER (PARTITION BY service_id) AS in_line
        FROM tickets
        WHERE status = 'waiting'
    )
    SELECT position, in_line FROM line WHERE id = :ticket_id
```

### Daily outcomes and service waits · FR-05

The daily CTE counts outcomes by Philippine join day. Served percentage uses decimal division. The service report keeps the date restriction in the LEFT JOIN and counts ticket IDs so an empty service shows zero. A dash indicates no recorded call.

![Five students, daily outcomes, average waits and departures](screenshots/reports.png)

```sql
WITH daily AS (
        SELECT (created_at AT TIME ZONE 'Asia/Manila')::date AS day,
               count(*) AS joined,
               count(*) FILTER (WHERE status = 'served') AS served,
               count(*) FILTER (WHERE status = 'no-show') AS no_show,
               count(*) FILTER (WHERE status = 'left') AS left_queue
        FROM tickets
        WHERE created_at >= ((now() AT TIME ZONE 'Asia/Manila')::date - 6)
                            AT TIME ZONE 'Asia/Manila'
        GROUP BY 1
    )
    SELECT daily.*, round(100.0 * served / joined, 1) AS served_pct
    FROM daily ORDER BY day DESC
```

```sql
SELECT s.name, count(t.id) AS tickets,
           avg(t.called_at - t.created_at) AS avg_wait
    FROM services s LEFT JOIN tickets t ON t.service_id = s.id
        AND (t.created_at AT TIME ZONE 'Asia/Manila')::date =
            (now() AT TIME ZONE 'Asia/Manila')::date
    GROUP BY s.id, s.name ORDER BY tickets DESC, s.name
```

### Ms. Elena's departure report · FR-05 and FR-07

The bottom-right table in the [same report capture](screenshots/reports.png) counts tickets marked left by service and day of joining. The schema has no timestamp for the actual departure. This distinction matters for visits that cross midnight.

```sql
SELECT (t.created_at AT TIME ZONE 'Asia/Manila')::date AS day,
           s.name, count(*) AS departures
    FROM tickets t JOIN services s ON s.id = t.service_id
    WHERE t.status = 'left'
      AND t.created_at >= ((now() AT TIME ZONE 'Asia/Manila')::date - 6)
                          AT TIME ZONE 'Asia/Manila'
    GROUP BY 1, s.name ORDER BY day DESC, departures DESC, s.name
```

## Correctness

The app created tickets 1–4 for Enrollment Concern and 5 for Academic Record Inquiry. Staff called and served 1 and 2. Student 4 left. In the isolated database the five join times were then aligned twelve minutes before capture and the two call delays fixed at two and four minutes. This makes the averages deterministic. Manila dates use the join timestamp since there is no departure timestamp.

| Question | Expected by hand | Observed | Match |
| --- | --- | --- | --- |
| Initial position | Ticket 2 is 2 of 4, ticket 5 is 1 of 1 | 2/4 and 1/1 | Yes |
| After status changes | 3 and 5 each first, others unranked | 1/1 per service, three null positions | Yes |
| Daily summary | 5 joined, 2 served, 0 no-shows, 1 left, 2/5 = 40.0% | 5, 2, 0, 1, 40.0% | Yes |
| Today by service | Enrollment 4, Academic 1, Document 0 | 4, 1, 0 | Yes |
| Mean wait | (2 + 4) / 2 = 3 minutes, other services lack calls | 3.0 min, dash, dash | Yes |
| Long wait | 3 and 5 waited over 3 minutes | Both flagged | Yes |
| Departures | One Enrollment Concern departure | One | Yes |

The dashboard compares waiting tickets with the historical mean across all recorded calls. The daily tables cover the current Manila date and six preceding dates. A missing average does not flag any ticket.

The [empty report](screenshots/empty.png) also kept all three services visible before the first join.

## Concurrency

With ordinary FOR UPDATE, the second session waited and returned ticket 3 after the first reader committed. With SKIP LOCKED it returned ticket 6 while the first still held 3. Two simultaneous web calls then claimed 3 and 6 separately. The API and dashboard use the same transaction. See [session output and the duplicate-join race](concurrency.md).

## Performance

PostgreSQL 17, isolated database, 50 synthetic students, three services and 200,000 visits. The existing unique index permits only one active row per student and service. Each of the first 150 rows uses a distinct pair. The rest simulate closed visits across 90 days.

### Before revision 235dbe2942e7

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

### After the migration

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

[Reproduce the dataset and benchmark](performance.md).

## API

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| GET /api/v1/services | Active registrar services | 200 | 400 | FR-06 |
| GET /api/v1/tickets | Filter and page queue tickets | 200 | 400 | FR-08 |
| GET /api/v1/tickets/{id} | Read position and status | 200 | 404 | FR-02, FR-11 |
| POST /api/v1/tickets | Join an open service | 201 | 400, 409, 422 | FR-01, NFR-05 |
| PATCH /api/v1/tickets/{id} | Change status | 200 | 400, 404, 409, 422 | FR-03, FR-07 |
| DELETE /api/v1/tickets/{id} | Remove a mistaken ticket | 204 | 404 | FR-12 |
| POST /api/v1/services/{id}/call-next | Call oldest unlocked waiting ticket | 200 | 404, 409 | FR-03 |
| GET /api/v1/arrivals | List recorded check-ins | 200 | 400 | FR-04 |
| POST /api/v1/arrivals | Confirm arrival for a ticket | 201 | 400, 404, 409, 422 | FR-04 |

[Requests, pagination and actual response examples](../api.md) cover all nine endpoints. The following images render captured Newman requests and responses.

| Successful join | Invalid student |
| --- | --- |
| ![201 and Location](screenshots/api-success.png) | ![422 with field errors](screenshots/api-error.png) |

## Tests

Newman, the command-line Postman runner, executed [the v2.1 collection](RegistrarQueue.postman_collection.json) on a freshly migrated and seeded test database. All 25 requests completed and all 50 assertions passed. The collection includes both outcomes for every endpoint, a duplicate join, invalid status transition, repeated arrival, empty line, missing path and wrong method.

![Captured Newman CLI summary rendered in Chrome](screenshots/runner.png)

## Reflection

A difficult part was keeping position correct when several counters and the mobile client read the same line. Filtering a window down to one ticket too early would make everyone first. Another challenge was generating a realistic benchmark without violating the existing active-ticket constraint. Before Flutter integration, I would add authenticated student access and limit staff actions to authorized accounts. The current prototype uses synthetic data and has no login.

## Declaration

OpenAI ChatGPT and Codex assisted with planning, SQL, Flask routes, the Postman collection, synthetic test data, automated checks, screenshots and documentation. The implementation adapts the CCC181 Week 5 and 6 activity to the registrar schema and builds on the Week 3 personas and Week 4 report. Chrome captured the web pages. The API examples and runner image use actual Newman output. See the [seven-minute demo plan](demo-plan.md).
