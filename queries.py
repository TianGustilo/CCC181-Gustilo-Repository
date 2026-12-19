"""PostgreSQL queries shared by the registrar dashboard and JSON API."""
from sqlalchemy import text

from models import Ticket, db


WAITING_LIST = text("""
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
""")


def waiting_list(service_id=None):
    return db.session.execute(WAITING_LIST, {"service_id": service_id}).mappings().all()


POSITION = text("""
    WITH line AS (
        SELECT id,
               row_number() OVER (PARTITION BY service_id ORDER BY created_at, id) AS position,
               count(*) OVER (PARTITION BY service_id) AS in_line
        FROM tickets
        WHERE status = 'waiting'
    )
    SELECT position, in_line FROM line WHERE id = :ticket_id
""")


def queue_position(ticket_id):
    row = db.session.execute(POSITION, {"ticket_id": ticket_id}).first()
    return (row.position, row.in_line) if row else (None, None)


DAILY_SUMMARY = text("""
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
""")

SERVICES_TODAY = text("""
    SELECT s.name, count(t.id) AS tickets,
           avg(t.called_at - t.created_at) AS avg_wait
    FROM services s LEFT JOIN tickets t ON t.service_id = s.id
        AND (t.created_at AT TIME ZONE 'Asia/Manila')::date =
            (now() AT TIME ZONE 'Asia/Manila')::date
    GROUP BY s.id, s.name ORDER BY tickets DESC, s.name
""")

DEPARTURES = text("""
    SELECT (t.created_at AT TIME ZONE 'Asia/Manila')::date AS day,
           s.name, count(*) AS departures
    FROM tickets t JOIN services s ON s.id = t.service_id
    WHERE t.status = 'left'
      AND t.created_at >= ((now() AT TIME ZONE 'Asia/Manila')::date - 6)
                          AT TIME ZONE 'Asia/Manila'
    GROUP BY 1, s.name ORDER BY day DESC, departures DESC, s.name
""")


def report_rows(statement):
    return db.session.execute(statement).mappings().all()


def call_next(service_id):
    """Claim one registrar ticket without blocking another counter."""
    stmt = (
        db.select(Ticket)
        .filter_by(service_id=service_id, status="waiting")
        .order_by(Ticket.created_at, Ticket.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    ticket = db.session.scalar(stmt)
    if ticket is not None:
        ticket.status = "called"
        ticket.called_at = db.func.now()
    db.session.commit()
    return ticket
