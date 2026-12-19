"""PostgreSQL queries shared by the registrar dashboard and JSON API."""
from sqlalchemy import text

from models import Ticket, db


WAITING_LIST = text("""
    SELECT t.id, t.service_id, u.name AS person, s.name AS service,
           t.status, t.created_at, t.arrived_at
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
