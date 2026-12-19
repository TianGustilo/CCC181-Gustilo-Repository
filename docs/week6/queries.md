# Registrar query checks

## Dashboard round trips · FR-08

SQLAlchemy's before_cursor_execute event counted SELECTs during one unfiltered GET /staff in a fresh session with five distinct students. The Week 4 page executed seven SELECTs (tickets, services and five user lookups). The new page executes two, one for the service selector and one join for all queue rows. The service selector had already loaded the services in the old session.

Both responses returned 200 and displayed five rows. PostgreSQL counted five waiting or called tickets. Filtering the join gave four for Enrollment Concern and one for Academic Record Inquiry. The same five students form the report example below.
