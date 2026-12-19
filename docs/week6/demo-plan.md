# RegistrarQueue · seven-minute web and API demo

Use synthetic data. Start Docker, apply migrations and seed in advance. Keep an empty test database for the API collection. Use Enrollment Concern for the web demo and leave Academic Record Inquiry empty for the runner. Verify both are open. Prepare a phone-width tab and a second staff tab.

| Clock | Focus | Demonstration |
| --- | --- | --- |
| 0:00–1:00 | Problem | Jad checks his place between classes. Ms. Elena manages the MSU-IIT counter. Introduce the MVP from joining to service completion. |
| 1:00–3:00 | Web | Join as a second student, show the fixed ticket ID and changing position, call the first from Staff and serve them. Show the refresh on My Place. |
| 3:00–4:00 | Data | Show the [ERD](../week4/erd.png), ticket status in psql and [Reports](screenshots/reports.png). Point to the service with zero joins. |
| 4:00–6:00 | API | Run [RegistrarQueue](RegistrarQueue.postman_collection.json) in order. Show the new ticket Location, arrival and call time, then repeat the invalid student request and explain 422. |
| 6:00–7:00 | Code | Explain the service partition and ID tie-breaker in POSITION, then show how Call Next skips a locked ticket. |

```sql
SELECT id, service_id, status, created_at, called_at
FROM tickets ORDER BY id DESC LIMIT 6;
```

## Failure plan

Keep the [report](report.md), screenshots, SQL plans and runner summary open locally. If the database fails, show the captured five-ticket run and trace the handler in source. If the network fails, use localhost and local screenshots. The Bootstrap CDN may be unavailable. If the collection has a nonempty queue, switch to a clean test instance before running writes.

## Questions to practise aloud

- **Why three tables?** A person can return and use multiple services. Each ticket links one visit to a student and a service. Foreign keys protect referenced parents. Leaving preserves the visit. Confirmed deletion removes it.
- **Why one join?** One statement joins active tickets to names and services. The service selector uses a separate query. The partial waiting index matches service equality and creation order.
- **What if two counters click?** The first transaction locks its selected row. The second skips the lock and can take the next available row. The partial unique index separately prevents a duplicate active join.
- **Why PATCH?** Only status changes. PUT normally replaces the resource. A malformed object gives 400, invalid fields 422 and an impossible transition 409.
- **What if someone bypasses the form?** Flask checks types and rules. PostgreSQL enforces foreign keys, status checks and uniqueness. The API rolls back conflicting joins.
- **Where is the process evidence?** Start at [issue #7](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/7), open the feature/week6-api branch and follow the report's PR link.

## Rehearsal

Time one spoken run, record the total and shorten sections that exceed their slot. For the final presentation, reserve another two to three minutes for the Flutter client and incorporate feedback.
