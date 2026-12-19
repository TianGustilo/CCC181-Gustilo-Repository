# Week 4 schema self-review

## Review entries

### 1. Stable queue ordering

**Works well:** Ticket creation times let the app calculate queue order without storing a position that would become stale whenever the queue changes.

**Problem:** Two tickets can have the same `created_at`, so ordering only by time may not produce a stable order for staff (Part 3, question 1).

**Change:** Order by `created_at` and then the unique ticket `id`. The schema notes this tie-breaker; no extra column is needed.

### 2. Duplicate joins and input mistakes

**Works well:** The partial unique index prevents a student from accidentally holding two waiting or called tickets for the same service.

**Problem:** users.email's `NOT NULL` and `UNIQUE` do not catch an email typo that still looks like a valid address, and a foreign key cannot tell whether the student selected the intended service (question 4/bad data).

**Change:** Keep database uniqueness and foreign-key checks. Validate email format and **show** the selected service before submission in the application; ask the student to confirm their contact details. A valid-looking typo cannot be reliably detected by a schema constraint so this must be validated by the student's end.

### 3. Service availability

**Works well:** `is_open` gives the student-facing app the service availability needed before a student joins.

**Problem:** A foreign key only confirms that a service exists; it does not stop a direct ticket insert for a closed service (question 4).

**Change:** Keep the normalized schema and require the application to check `is_open` when creating a ticket. Test that check with the join flow and its database transaction in Parts 7 (creating join queue in POSTGRESQL) and 10 (Bad data prevention checks). Add database-side enforcement if direct database writers are introduced.

### 4. History and access control

**Works well:** `ON DELETE RESTRICT` protects ticket history, and the `role` check limits the stored roles to student and staff.

**Problem:** A role value is not authentication, and a foreign key alone does not ensure a ticket's user has the student role (questions 4 and 5).

**Change:** Keep `RESTRICT` and the role field, but do not treat them as staff authentication. The application must allow only students to own tickets; staff authentication is still required by NFR-03 and is scheduled for Week 11. Revisit database-side role enforcement if the database will accept writes outside the application.

## Coverage and normalization

- **COVERAGE:** FR-01 through FR-04, FR-06 through FR-09, FR-11 and FR-12, the in-scope functional requirements marked as storing data, map to the tables or columns in `schema.md`. Part 9 added FR-09 service management. FR-05 remains outside scope. FR-10 (call notifications) is marked as not storing data and does not require a schema column.
- NFR-05 (Simultaneous joins don't give same queue number, no double joining)
is addressed by generated unique ticket IDs and the partial unique index. 
- NFR-06 is addressed by persistent PostgreSQL storage, not by a separate column. 
- NFR-03 staff authentication is explicitly deferred to Week 11; this schema only records a role. 
- NFR-07 secret handling (backend) and NFR-08  accessibility (tests all passed with 90+ scores) do not require schema columns.
- No column is unused: person details support joining, service details support selection and availability, and ticket fields support queue operations and status changes.
- **NORMALIZATION:** Person, service, and ticket facts each have one canonical table. Queue position is computed rather than stored; no waiting-time features or reports are modeled.
- Every time value uses `timestamptz`; IDs and counts are numeric, and availability flags are boolean.

## Part 9 changes

The updated ERD includes `services.active`, `services.avg_minutes` and `tickets.called_at`. An inactive service keeps its tickets and disappears from the join form. A closed active service remains visible. Average service duration is staff input and does not generate student wait estimates.

## Original ERD review

After the one-hour break, I checked the ERD against the schema and requirements. The three tables and their columns, primary and foreign keys, and relationships match 2b and 2c. The `1` ends are beside `users` and `services`; the `N` ends are beside `tickets`. The role check names the supported roles. No staff-manager relationship is shown because the schema does not record which staff member handled a ticket. I found no further changes needed.

