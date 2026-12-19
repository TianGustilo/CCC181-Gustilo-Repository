# Week 4 persistence evidence

**NFR-06 passed on December 19, 2026.** The same five rows came back after Flask and PostgreSQL restarted. A separate rebuild from an empty volume also accepted a new ticket.

## 11a. Restart with the volume intact

The run used PostgreSQL 17 in an isolated Compose project named `w4proofc18119`. A temporary copy of [compose.yaml](../../compose.yaml) changed the container name to `w4proofc18119-db` and the host binding to `127.0.0.1:55449`. Flask used port 5059 and a database URL pointing to that test instance. All student details were synthetic.

1. Start the isolated database, wait for a healthy status, apply the migrations and run the seed command.
2. Submit six joins through the browser. Serve ticket 1 after calling it, call ticket 3 in Academic Record Inquiry, let ticket 4 leave and confirm deletion of test entry 6. The remaining five rows span two services.
3. Open the unfiltered dashboard and run the query below with psql. Capture both views.
4. Stop the test Flask process. Run `docker compose down` for the isolated project. Its `docker compose ps -q` returned no container IDs.
5. Run `docker compose up -d --wait` in that project. Confirm PostgreSQL is healthy, restart Flask, then capture the same views without seeding again.

```sql
SELECT id, status, service_id, created_at FROM tickets ORDER BY id;
```

The SQL images show the query and verbatim psql output rendered in Chrome. PostgreSQL displayed UTC. The dashboard displayed Philippine time (UTC+8).

### Before restart

![Dashboard before restart with active tickets 2, 3 and 5](screenshots/staff-before.png)

![Query before restart showing five saved tickets](screenshots/sql-before.png)

### After restart

![Dashboard after restart with the same three active tickets](screenshots/staff-after.png)

![Query after restart with identical statuses and timestamps](screenshots/sql-after.png)

The complete query outputs matched exactly. The dashboard showed only tickets 2, 3 and 5 because ticket 1 was served and ticket 4 left. Both historical rows remained in PostgreSQL.

## 11b. Rebuild from an empty volume

Only the isolated test project was removed with `down -v`. The regular development volume stayed in place. With a new volume and a healthy PostgreSQL container, the following commands recreated the schema and starting data.

```powershell
flask --app app db upgrade
flask --app app seed
```

The migration log progressed from an empty database through `ecd82bee2b01`, `6803ca0133eb` and `d495b81ce209`. The join form listed Academic Record Inquiry, Document Request and Enrollment Concern. A browser submission for Enrollment Concern created ticket 1. The query returned one row with service ID 1, status `waiting` and creation time `2026-12-19 06:00:02.217242+00`.

![First ticket issued after rebuilding the database](screenshots/rebuilt.png)
