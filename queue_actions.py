"""Business rules for the HTML join form and JSON clients."""
import re

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from models import Service, Ticket, User, db


class JoinConflict(Exception):
    """A unique student identifier or active ticket already exists."""


def clean(value):
    return value.strip() if isinstance(value, str) and "\x00" not in value else ""


def join_queue(data):
    name = clean(data.get("name"))
    email = clean(data.get("email")).lower()
    student_id = clean(data.get("student_id"))
    service_id = data.get("service_id")
    errors = {}
    if not name or len(name) > 120:
        errors["name"] = "Enter your name (up to 120 characters)."
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+", email):
        errors["email"] = "Enter a valid email address."
    if not student_id or len(student_id) > 24:
        errors["student_id"] = "Enter your student ID (up to 24 characters)."

    service = None
    if type(service_id) is int and 0 < service_id <= 2147483647:
        service = db.session.get(Service, service_id, with_for_update={"read": True})
    if service is None or not service.active:
        errors["service_id"] = "Choose an active service."
    elif not service.is_open:
        errors["service_id"] = "That service is currently closed."
    if errors:
        return None, errors

    user = db.session.scalar(db.select(User).filter_by(email=email))
    if user is None:
        user = User(name=name, email=email, student_id=student_id, role="student")
    elif user.role != "student" or user.student_id != student_id:
        return None, {"student_id": "Check the student ID and email combination."}

    ticket = Ticket(user=user, service=service)
    db.session.add(ticket)
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise JoinConflict("Check your student details and existing active tickets.") from error
    return ticket, {}


def record_arrival(ticket):
    if ticket.status not in ("waiting", "called"):
        return "Arrival can only be confirmed for an active ticket."
    if ticket.arrived_at is not None:
        return "Arrival has already been confirmed."
    ticket.arrived_at = func.now()
    db.session.commit()
    return None
