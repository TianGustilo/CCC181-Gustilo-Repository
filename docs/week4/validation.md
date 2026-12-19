# Week 4 validation

On December 19, 2026, a separate Flask process used a temporary PostgreSQL database migrated through `d495b81ce209`. The database had one student (ID 1, `ana@example.org`, student ID `S1`) and three services. Service 1 was open, 2 was inactive and 3 was closed. The temporary database was removed after the checks.

## Browser form and Flask

The browser rows describe the HTML returned by GET /join. Native browser prompts were not exercised interactively.

Each curl request bypassed the form. The baseline fields were name `Sam`, email `sam@example.org`, student ID `S2` and service ID `1`. Only the fields listed below changed. Before the first request and after **each** POST, psql returned **1 user and 0 tickets**.

```sql
SELECT (SELECT count(*) FROM users), (SELECT count(*) FROM tickets);
```

| Rule | Layer | How I tested it | What happened |
| --- | --- | --- | --- |
| Required fields | Browser | Inspected the returned form and service placeholder | Name, email, student ID and service are required. The placeholder has an empty value. Native validation is enabled. |
| Text lengths | Browser | Compared maxlength with the user columns | Name 120, email 254 and student ID 24 match the schema. |
| Email format | Browser | Inspected the input type | The form uses `type="email"`. |
| Multiple invalid fields | Flask | Empty name and student ID, `not-an-email`, service 999 | HTTP 400 with all four field errors |
| Missing @ | Flask | `email=not-an-email` | HTTP 400, Enter a valid email address. |
| Repeated @ | Flask | `email=a@@example.org` | HTTP 400, Enter a valid email address. |
| Name length | Flask | 200 copies of A | HTTP 400, Enter your name (up to 120 characters). |
| Student ID length | Flask | 25 copies of S | HTTP 400, Enter your student ID (up to 24 characters). |
| Inactive service | Flask | `service_id=2` | HTTP 400, Choose a service. |
| Closed service | Flask | `service_id=3` | HTTP 400, That service is currently closed. |
| Missing service | Flask | `service_id=999` | HTTP 400, Choose a service. |

Example request using the default local port and the sample service ID

```powershell
curl.exe -i http://127.0.0.1:5000/join -d "name=Sam" -d "email=not-an-email" -d "student_id=S2" -d "service_id=1"
```

## Direct PostgreSQL checks

The valid insert created the ticket used for the update and deletion checks. Each subsequent statement ran separately in psql. The last column records the exact PostgreSQL error line.

| Rule | Layer | How I tested it | What happened |
| --- | --- | --- | --- |
| Ticket defaults | Database | `INSERT INTO tickets(user_id,service_id) VALUES (1,1) RETURNING id,status,created_at;` | ID 1, `waiting`, `2026-12-19 04:46:29.991461+00` |
| FOREIGN KEY · service | Database | `INSERT INTO tickets(user_id,service_id) VALUES (1,999);` | `ERROR:  insert or update on table "tickets" violates foreign key constraint "tickets_service_id_fkey"` |
| CHECK · status | Database | `UPDATE tickets SET status='lost' WHERE id=1;` | `ERROR:  new row for relation "tickets" violates check constraint "ck_tickets_status"` |
| UNIQUE · email | Database | `INSERT INTO users(name,email,student_id) VALUES ('Copy','ana@example.org','S2');` | `ERROR:  duplicate key value violates unique constraint "users_email_key"` |
| CHECK · positive duration | Database | `INSERT INTO services(name,avg_minutes) VALUES ('Test',0);` | `ERROR:  new row for relation "services" violates check constraint "ck_services_avg_minutes"` |
| RESTRICT · service history | Database | `DELETE FROM services WHERE id=1;` | `ERROR:  update or delete on table "services" violates foreign key constraint "tickets_service_id_fkey" on table "tickets"` |
| NOT NULL · service name | Database | `INSERT INTO services(name) VALUES (NULL);` | `ERROR:  null value in column "name" of relation "services" violates not-null constraint` |
| UNIQUE · active ticket per student and service | Database | `INSERT INTO tickets(user_id,service_id) VALUES (1,1);` | `ERROR:  duplicate key value violates unique constraint "uq_tickets_active_user_service"` |
| PRIMARY KEY · service ID | Database | `INSERT INTO services(id,name) VALUES (1,'Other');` | `ERROR:  duplicate key value violates unique constraint "services_pkey"` |
| CHECK · student ID required | Database | `INSERT INTO users(name,email) VALUES ('Sam','sam@example.org');` | `ERROR:  new row for relation "users" violates check constraint "ck_users_student_id_required"` |
| CHECK · arrival time | Database | `UPDATE tickets SET arrived_at=created_at - interval '1 minute' WHERE id=1;` | `ERROR:  new row for relation "tickets" violates check constraint "ck_tickets_arrived_after_created"` |
| CHECK · role | Database | `UPDATE users SET role='other' WHERE id=1;` | `ERROR:  new row for relation "users" violates check constraint "ck_users_role"` |
| FOREIGN KEY · user | Database | `INSERT INTO tickets(user_id,service_id) VALUES (999,1);` | `ERROR:  insert or update on table "tickets" violates foreign key constraint "tickets_user_id_fkey"` |
| RESTRICT · user history | Database | `DELETE FROM users WHERE id=1;` | `ERROR:  update or delete on table "users" violates foreign key constraint "tickets_user_id_fkey" on table "tickets"` |

## SQL string construction

The assigned Git search returned no matches (exit code 1). It checks tracked Python files for the listed uppercase SQL verbs in f-strings.

```bash
git grep -nE "f[\"'].*(SELECT|INSERT|UPDATE|DELETE)" -- "*.py"
```
