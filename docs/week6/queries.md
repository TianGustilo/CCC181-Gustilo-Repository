# Registrar query checks

## Dashboard round trips · FR-08

SQLAlchemy's before_cursor_execute event counted SELECTs during one unfiltered GET /staff in a fresh session with five distinct students. The Week 4 page executed seven SELECTs (tickets, services and five user lookups). The new page executes two, one for the service selector and one join for all queue rows. The service selector had already loaded the services in the old session.

Both responses returned 200 and displayed five rows. PostgreSQL counted five waiting or called tickets. Filtering the join gave four for Enrollment Concern and one for Academic Record Inquiry. The same five students form the report example below.


## Five-ticket check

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

## WAITING_LIST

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

## POSITION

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

## DAILY_SUMMARY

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

## SERVICES_TODAY

```sql
SELECT s.name, count(t.id) AS tickets,
           avg(t.called_at - t.created_at) AS avg_wait
    FROM services s LEFT JOIN tickets t ON t.service_id = s.id
        AND (t.created_at AT TIME ZONE 'Asia/Manila')::date =
            (now() AT TIME ZONE 'Asia/Manila')::date
    GROUP BY s.id, s.name ORDER BY tickets DESC, s.name
```

## DEPARTURES

```sql
SELECT (t.created_at AT TIME ZONE 'Asia/Manila')::date AS day,
           s.name, count(*) AS departures
    FROM tickets t JOIN services s ON s.id = t.service_id
    WHERE t.status = 'left'
      AND t.created_at >= ((now() AT TIME ZONE 'Asia/Manila')::date - 6)
                          AT TIME ZONE 'Asia/Manila'
    GROUP BY 1, s.name ORDER BY day DESC, departures DESC, s.name
```
