# Registrar queue · Week 6 plan

[Issue #7](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/7) extends the [requirements](../requirements.md) with staff reports and a JSON interface. Arrival confirmations use the existing tickets.arrived_at field. The mobile client needs no student directory.

## Questions

| Question | Persona | Requirement | Query |
| --- | --- | --- | --- |
| Who is waiting or called, for which service? | Ms. Elena | FR-08 | Join tickets, users and services |
| What number am I out of how many? | Jad | FR-02, FR-11 | Partition waiting rows by service, rank by join time and ID |
| How many joined, were served, left or missed a call by Manila day? | Ms. Elena | FR-05 | Daily CTE, filtered counts and percentage |
| What is the average time to call today, including services with zero visits? | Ms. Elena | FR-05 | Left join and interval average |
| Who has waited longer than our historical average? | Ms. Elena | FR-08 | Scalar subquery |
| How many students left each service by day of joining? | Ms. Elena | FR-05 | Group by service and local join date, count left tickets |
| Can two counters call distinct students? | Ms. Elena | FR-03, NFR-05 | Ordered row lock with SKIP LOCKED |
| Who has already checked in? | Ms. Elena | FR-04 | Filter tickets with an arrival timestamp |

## API contract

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

All lists use a stable order, a default limit of 20 and a maximum of 100. Persist changes in PostgreSQL (NFR-06). Keep configuration out of Git and student names, IDs and emails out of API responses (NFR-07, NFR-03). Authentication is scheduled in issue #5.
