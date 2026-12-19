# Virtual Registrar Queue System · Week 4

## Title details

**Tian Gustilo** · 2023-0129 · CS3 · December 19, 2026

MSU-IIT University Registrar · Flask and PostgreSQL 17 in Docker

[Week 4 pull request lookup](https://github.com/TianGustilo/CCC181-Gustilo-Repository/pulls?q=is%3Apr+head%3Afeature%2Fweek4-database) · [Issue #4](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/4)

## Requirements

The [requirements](../requirements.md) list 12 functional and 8 non-functional requirements. The MVP covers joining, checking position, calling and closing tickets, leaving, and viewing the queue (FR-01, FR-02, FR-03, FR-07, FR-08). Its quality requirements cover usability, staff access, data integrity, persistence, secret handling and accessibility (NFR-02, NFR-03, NFR-05, NFR-06, NFR-07, NFR-08). Staff login is scheduled for [Week 11](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/5).

A student ranked clear position, persistent tickets and staff-only actions highest. The student also wanted to know whether the registrar was open. My Place now separates the permanent ticket number from the number of people ahead. The join form labels closed services and hides inactive ones.

## ERD

![Users and services each have a one-to-many relationship with tickets](erd.png)

Each ticket belongs to one student and one service. A student can have many tickets over time, and a service can receive many tickets. Both foreign keys restrict deletion of referenced rows. See the [schema and normalization review](schema.md).

## Schema

PostgreSQL produced these definitions after all three migrations.

### `\d users`

```text
                                      Table "public.users"
   Column   |          Type          | Collation | Nullable |              Default
------------+------------------------+-----------+----------+-----------------------------------
 id         | integer                |           | not null | nextval('users_id_seq'::regclass)
 name       | character varying(120) |           | not null |
 email      | character varying(254) |           | not null |
 student_id | character varying(24)  |           |          |
 role       | character varying(20)  |           | not null | 'student'::character varying
Indexes:
    "users_pkey" PRIMARY KEY, btree (id)
    "users_email_key" UNIQUE CONSTRAINT, btree (email)
    "users_student_id_key" UNIQUE CONSTRAINT, btree (student_id)
Check constraints:
    "ck_users_role" CHECK (role::text = ANY (ARRAY['student'::character varying, 'staff'::character varying]::text[]))
    "ck_users_student_id_required" CHECK (role::text <> 'student'::text OR student_id IS NOT NULL)
Referenced by:
    TABLE "tickets" CONSTRAINT "tickets_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT
```

### `\d services`

```text
                                      Table "public.services"
   Column    |          Type          | Collation | Nullable |               Default
-------------+------------------------+-----------+----------+--------------------------------------
 id          | integer                |           | not null | nextval('services_id_seq'::regclass)
 name        | character varying(100) |           | not null |
 is_open     | boolean                |           | not null | false
 active      | boolean                |           | not null | true
 avg_minutes | integer                |           |          |
Indexes:
    "services_pkey" PRIMARY KEY, btree (id)
    "services_name_key" UNIQUE CONSTRAINT, btree (name)
Check constraints:
    "ck_services_avg_minutes" CHECK (avg_minutes > 0)
Referenced by:
    TABLE "tickets" CONSTRAINT "tickets_service_id_fkey" FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE RESTRICT
```

### `\d tickets`

```text
                                       Table "public.tickets"
   Column   |           Type           | Collation | Nullable |               Default
------------+--------------------------+-----------+----------+-------------------------------------
 id         | integer                  |           | not null | nextval('tickets_id_seq'::regclass)
 user_id    | integer                  |           | not null |
 service_id | integer                  |           | not null |
 status     | character varying(20)    |           | not null | 'waiting'::character varying
 created_at | timestamp with time zone |           | not null | now()
 arrived_at | timestamp with time zone |           |          |
 called_at  | timestamp with time zone |           |          |
Indexes:
    "tickets_pkey" PRIMARY KEY, btree (id)
    "uq_tickets_active_user_service" UNIQUE, btree (user_id, service_id) WHERE status::text = ANY (ARRAY['waiting'::character varying, 'called'::character varying]::text[])
Check constraints:
    "ck_tickets_arrived_after_created" CHECK (arrived_at IS NULL OR arrived_at >= created_at)
    "ck_tickets_status" CHECK (status::text = ANY (ARRAY['waiting'::character varying, 'called'::character varying, 'served'::character varying, 'no-show'::character varying, 'left'::character varying]::text[]))
Foreign-key constraints:
    "tickets_service_id_fkey" FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE RESTRICT
    "tickets_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT
```

## Design decisions

1. **Position changes while the ticket number stays fixed (FR-02).** Counting earlier waiting tickets for the same service lets Jad see progress without rewriting the remaining tickets after each call.
2. **A return visit needs a new ticket (NFR-05).** The partial unique index covers waiting and called tickets. Once a ticket closes, that student can join the same service again.
3. **Pausing a queue and retiring a service have different effects (FR-06, FR-09).** A closed service remains visible. An inactive service disappears from the join form while Ms. Elena retains the ticket history.

## Self-review

The [schema review](schema-review.md) found that two joins can share a timestamp. Ordering by ticket ID after creation time resolves ties. A service foreign key only verifies existence, so Flask checks availability before inserting. A role field alone cannot protect staff pages, which remain open in the local prototype.

## Migrations

| Revision | Change |
| --- | --- |
| [ecd82bee2b01](../../migrations/versions/ecd82bee2b01_initial_tables.py) | Creates users, services, tickets and the unique index for active tickets. |
| [6803ca0133eb](../../migrations/versions/6803ca0133eb_add_services_active.py) | Adds the active flag and makes existing services active by default. |
| [d495b81ce209](../../migrations/versions/d495b81ce209_record_calls_and_service_duration.py) | Adds call timestamps and a positive duration check for average service minutes. |

## CRUD

### Create · FR-01

`POST /join` created ticket 1 for Enrollment Concern.

![Ticket 1 issued after joining](screenshots/create.png)

### Read · FR-02

`GET /queue/2` displayed ticket 2 with one person ahead.

![My Place showing ticket number and queue position](screenshots/read.png)

### Update · FR-03

`POST /staff/tickets/1/serve` changed the called ticket to served. It left the active list and remained in the database.

![Staff confirmation after serving ticket 1](screenshots/update.png)

### Soft delete · FR-07

`POST /queue/4/leave` marked ticket 4 as left. The restart query below still includes it.

![Confirmation after leaving the queue](screenshots/leave.png)

### Hard delete · FR-12

`POST /staff/tickets/6/delete` removed the synthetic test entry after confirmation. The database retained tickets 1 through 5.

![Staff dashboard confirming deletion of ticket 6](screenshots/delete.png)

## Validation

The [validation record](validation.md) covers browser input limits, eight rejected curl requests and thirteen rejected SQL operations. Every invalid POST returned 400 and left both row counts unchanged. The most informative database error was `duplicate key value violates unique constraint "uq_tickets_active_user_service"`. It identifies exactly which rule blocked a second active ticket, even when the request bypassed Flask.

## Persistence

**NFR-06 passed.** All five tickets kept their IDs, statuses, services and exact creation times after Flask and PostgreSQL restarted. The two dashboard captures matched byte for byte. Only the three active tickets appear there. The SQL images display the captured psql output in Chrome.

| Before restart | After restart |
| --- | --- |
| ![Dashboard before restart](screenshots/staff-before.png) | ![Dashboard after restart](screenshots/staff-after.png) |
| ![Five rows before restart](screenshots/sql-before.png) | ![Five rows after restart](screenshots/sql-after.png) |

A clean volume accepted all three migrations. Seeding restored the three services, and the first join created a waiting ticket. The [persistence record](persistence.md) includes the full-size captures, test setup and rebuild result.

## Reflection

The hardest part for me was implementing the new Join form, My Place, Staff Dashboard and Manage Services together. One change can affect several screens. For example, when staff deactivate a service, it should disappear from Join while existing tickets remain available to staff.

The requirement I found most challenging to make testable was FR-02. “Show my place” could mean the ticket number or the number of people ahead. I can check the difference with two students waiting for the same service. When staff call the first student, the second should see “You're next!” while keeping the same ticket number.

For Week 5, Ms. Elena could compare how many students left each service by day of joining. Grouping by the Philippine date of `created_at` answers that question. Finding the exact time students left would require a separate timestamp.

## Declaration

OpenAI ChatGPT and Codex assisted with the Flask and SQLAlchemy changes, migration and validation checks, SQL explanations, automated browser captures, persistence comparison and drafting the documentation. The project used the CCC181 Week 4 instructions, the Week 3 personas and the anonymous student feedback recorded in the requirements.
