# Week 4 database schema

## 2a. Nouns from data-storing requirements

| Req ID | Requirement | Nouns | Table or column? |
| --- | --- | --- | --- |
| FR-01 | A student joins a selected registrar service queue using their name, student ID, and email. | **student**<br>**queue**<br>**service**<br>**name**<br>**student ID**<br>**email** | student → `users`<br>queue → no table; the active tickets form the queue<br>service → `services`<br>name → `users.name`<br>student ID → `users.student_id`<br>email → `users.email` |
| FR-02 | A student views queue position and the number being served, with ticket number distinguished from queue position. | **student**<br>**ticket number**<br>**queue position**<br>**number being served** | student → `users`<br>ticket number → `tickets.id`<br>queue position → computed from earlier waiting tickets; not a column<br>number being served → `tickets.id` for the ticket with `status = 'called'` |
| FR-03 | Authorized staff call the next student and record the call time and mark the transaction served or no-show. | **staff**<br>**student**<br>**transaction**<br>**call time**<br>**status** | staff → `users.role`<br>student → `tickets.user_id` → `users.id`<br>transaction → the `tickets` row<br>call time → `tickets.called_at`<br>status → `tickets.status` |
| FR-04 | A student confirms their arrival at the office. | **student**<br>**arrival**<br>**office** | student → `tickets.user_id` → `users.id`<br>arrival → `tickets.arrived_at` for that ticket<br>office → registrar setting; no separate database field is needed |
| FR-05 (Won't) | Staff view queue and waiting-time summaries by service. | **staff**<br>**queue**<br>**waiting-time summaries**<br>**service** | staff → `users.role`<br>queue → active `tickets`<br>waiting-time summaries → not implemented (Won't)<br>service → `services` |
| FR-06 | A student sees whether a service is open and accepting queue entries. | **student**<br>**service**<br>**open** status<br>**queue entries** | student → `users`<br>service → `services`<br>open status → `services.is_open`<br>queue entries → `tickets` |
| FR-07 | A student leaves the queue before being called. | **student**<br>**queue**<br>**ticket**<br>**called** status | student → `tickets.user_id` → `users.id`<br>queue → active `tickets` for the service<br>ticket → the `tickets` row; `tickets.status` becomes `left`<br>called status → `tickets.status` |
| FR-08 | Staff view waiting and called tickets for a selected service in order. | **staff**<br>**waiting tickets**<br>**called tickets**<br>**service**<br>**order** | staff → `users.role`<br>waiting tickets → rows in `tickets` where `status = 'waiting'`<br>called tickets → rows in `tickets` where `status = 'called'`<br>service → `tickets.service_id` → `services.id`<br>order → `tickets.created_at`, then `tickets.id` |
| FR-09 | Staff add, rename, or deactivate a service without deleting its ticket history. | **staff**<br>**service**<br>**ticket history** | staff → `users.role`<br>service → name, average duration, open and active flags in `services`<br>ticket history → rows in `tickets` prevent service deletion |
| FR-11 | My Place updates status and queue position after a staff action. | **My Place**<br>**status**<br>**queue position**<br>**staff action** | My Place → presentation only; not stored<br>status → `tickets.status`<br>queue position → computed from active `tickets`; not a column<br>staff action → updates `tickets.status` |
| FR-12 | Staff delete a mistaken ticket after confirmation. | **ticket** | `tickets.id` identifies the row. Cancellation leaves it intact. |

`queue` and `queue position` are not column names. A queue is the active ticket rows for a service; its position is calculated by counting waiting tickets ahead, ordered by `created_at` and then `id`. The ticket's `status` is its state (`waiting`, `called`, `served`, `no-show`, or `left`).

`created_at` records when the ticket joined and is used for queue order. `arrived_at` records when this ticket's student confirmed arrival; it is a timestamp for that visit, not a ticket state. The `status` column records whether a ticket is waiting, called, served, no-show, or left. Part 9 records the time of each call in `called_at`. It remains available after service or a no-show. Earlier calls have no recorded time.

The queue is not stored as a separate table. This version has no waiting-time estimates, predictions, or staff queue reports.

## 2b. Tables and columns

| Table | Columns |
| --- | --- |
| `users` | id, name, email, student_id, role |
| `services` | id, name, is_open, active, avg_minutes |
| `tickets` | id, user_id, service_id, status, created_at, arrived_at, called_at |

The three tables are related. `users` represents student and staff accounts; only users with the student role can own tickets. Staff authentication is deferred to Week 11, but the role field gives the application a place to distinguish staff from students. No password is stored in this Week 4 schema.

Ticket IDs are generated globally and do not reset by service or day. This preserves the Week 3 app's increasing ticket-number behavior and is stricter than the uniqueness requirement for each service and operating period.

## 2c. PostgreSQL types and constraints

| Table | Column | PostgreSQL type | Constraint | Why |
| --- | --- | --- | --- | --- |
| users | id | integer generated by identity | PRIMARY KEY | Stable identifier for a person |
| users | name | varchar(120) | NOT NULL | Name used for the queue ticket |
| users | email | varchar(254) | NOT NULL, UNIQUE | Contact address; avoid duplicate user records |
| users | student_id | varchar(24) | UNIQUE; nullable for staff | Student identifier is unique and not needed for staff users |
| users | role | varchar(20) | NOT NULL DEFAULT 'student', CHECK (role IN ('student', 'staff')) | Distinguishes students from staff |
| services | id | integer generated by identity | PRIMARY KEY | Stable service identifier for ticket history |
| services | name | varchar(100) | NOT NULL, UNIQUE | Service label shown to students and staff |
| services | is_open | boolean | NOT NULL DEFAULT false | Shows whether students can currently join this service |
| services | active | boolean | NOT NULL DEFAULT true | Hidden from the join form when inactive |
| services | avg_minutes | integer | NULL, CHECK (avg_minutes > 0) | Staff enter a positive duration on create or edit. Existing and seeded services can have unknown durations. |
| tickets | called_at | timestamptz | NULL | Database time when staff call a ticket |
| tickets | id | integer generated by identity | PRIMARY KEY | Globally unique ticket number; generated without races |
| tickets | user_id | integer | NOT NULL, FOREIGN KEY REFERENCES users(id) ON DELETE RESTRICT | Keeps the student associated with their ticket |
| tickets | service_id | integer | NOT NULL, FOREIGN KEY REFERENCES services(id) ON DELETE RESTRICT | Keeps each ticket associated with its service |
| tickets | status | varchar(20) | NOT NULL DEFAULT 'waiting', CHECK (status IN ('waiting', 'called', 'served', 'no-show', 'left')) | Limits tickets to known queue states |
| tickets | created_at | timestamptz | NOT NULL DEFAULT now() | Queue order uses the join time |
| tickets | arrived_at | timestamptz | NULL, CHECK (arrived_at IS NULL OR arrived_at >= created_at) | Records an arrival confirmation when one occurs |

Additional table-level constraints:

- `CHECK (role <> 'student' OR student_id IS NOT NULL)` requires an ID for each student. The application must also ensure that only users with `role = 'student'` can join a queue.
- The `status` constraint allows only known states. The application controls valid transitions: waiting to called, called to served or no-show, and waiting to left.
- Create a partial unique index on `(user_id, service_id)` for rows where `status IN ('waiting', 'called')`. This prevents a student from having two active tickets for one service while still allowing later visits.
- A ticket ID is globally unique, so two simultaneous joins cannot receive the same number. Queue position is computed, not stored; this schema contains no waiting-time estimates or summary reports.
- Before inserting a ticket, the application must verify that the selected service is active and open. The database foreign key confirms the service exists, but cannot by itself enforce the service's current open state.
- Student and service rows referenced by tickets use `ON DELETE RESTRICT` to prevent orphaned tickets. Staff can deactivate a service with history. Only unused services can be deleted.

## 2d. Relationships and ERD

One user can have many tickets, and each ticket belongs to exactly one user. One service can have many tickets, and each ticket belongs to exactly one service. A ticket's user must have the student role; staff accounts manage tickets but do not own student tickets.

![Entity-relationship diagram](erd.png)

The ERD shows the three tables, every column, primary and foreign keys, and both one-to-many relationships. Ticket-to-user and ticket-to-service deletion is restricted to prevent orphaned tickets.

## 2e. Normalization check

1. **1NF:** Every column stores one scalar value. Names, email addresses, statuses, and timestamps are not stored as lists.
2. **2NF:** There is no composite-key join table. Each table uses a single-column primary key, and its non-key columns describe that row.
3. **3NF:** Person facts are in `users`, service facts are in `services`, and visit-specific facts are in `tickets`. Service names and student contact details are not copied onto every ticket. Queue position is computed from tickets.
