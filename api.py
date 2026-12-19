"""Versioned registrar API. Keep student contact details out of responses."""
from flask import Blueprint, current_app, request, url_for
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from werkzeug.exceptions import HTTPException, BadRequest, NotFound

from models import Service, Ticket, db
from queries import call_next, queue_position
from queue_actions import JoinConflict, join_queue, record_arrival

api = Blueprint("api", __name__, url_prefix="/api/v1")
STATUSES = {"waiting", "called", "served", "no-show", "left"}


def problem(status, title, errors=None):
    body = {"status": status, "title": title}
    if errors:
        body["errors"] = errors
    return body, status


@api.app_errorhandler(HTTPException)
def http_error(error):
    if request.path != api.url_prefix and not request.path.startswith(api.url_prefix + "/"):
        return error
    response = error.get_response()
    response.data = current_app.json.dumps({"status": error.code, "title": error.name})
    response.content_type = "application/json"
    return response


@api.errorhandler(Exception)
def server_error(error):
    if isinstance(error, HTTPException):
        return http_error(error)
    db.session.rollback()
    current_app.logger.exception("Registrar API request failed")
    return problem(500, "Unable to process the request.")


def lookup(model, key, *, lock=False):
    if not 0 < key <= 2147483647:
        raise NotFound()
    return db.get_or_404(model, key, with_for_update=lock or None)


def service_json(service):
    return {"id": service.id, "name": service.name, "is_open": service.is_open,
            "avg_minutes": service.avg_minutes}


def ticket_json(ticket, rank=None):
    position, total = rank if rank is not None else queue_position(ticket.id)
    return {
        "id": ticket.id,
        "service_id": ticket.service_id,
        "service": ticket.service.name,
        "status": ticket.status,
        "position": position,
        "in_line": total,
        "created_at": ticket.created_at.isoformat(),
        "called_at": ticket.called_at.isoformat() if ticket.called_at else None,
        "arrived_at": ticket.arrived_at.isoformat() if ticket.arrived_at else None,
    }


def pagination(*filters):
    allowed = {"limit", "offset", *filters}
    args = request.args
    if any(key not in allowed or len(args.getlist(key)) != 1 for key in args):
        raise BadRequest()
    limit = args.get("limit", "20")
    offset = args.get("offset", "0")
    service = args.get("service_id")
    for value in (limit, offset, service):
        if value is not None and not (value.isascii() and value.isdigit() and len(value) <= 10):
            raise BadRequest()
    if not 1 <= int(limit) <= 100 or int(offset) > 2147483647:
        raise BadRequest()
    if service and not 1 <= int(service) <= 2147483647:
        raise BadRequest()
    return int(limit), int(offset), int(service) if service else None


def page(stmt, serializer, limit, offset):
    total = db.session.scalar(db.select(func.count()).select_from(stmt.order_by(None).subquery()))
    rows = db.session.scalars(stmt.limit(limit).offset(offset))
    return {"items": [serializer(row) for row in rows], "total": total,
            "limit": limit, "offset": offset}


@api.get("/services")
def list_services():
    limit, offset, _ = pagination()
    stmt = db.select(Service).filter_by(active=True).order_by(Service.name, Service.id)
    return page(stmt, service_json, limit, offset)


@api.get("/tickets")
def list_tickets():
    limit, offset, service = pagination("status", "service_id")
    status = request.args.get("status", "waiting")
    if status not in STATUSES:
        return problem(400, "Unknown ticket status.")
    stmt = db.select(Ticket).filter_by(status=status)
    if service is not None:
        stmt = stmt.filter_by(service_id=service)
    total = db.session.scalar(db.select(func.count()).select_from(stmt.subquery()))
    order = (Ticket.created_at, Ticket.id)
    if status == "waiting":
        # Window functions run before pagination, preserving each service's true rank.
        stmt = stmt.add_columns(
            func.row_number().over(partition_by=Ticket.service_id, order_by=order),
            func.count().over(partition_by=Ticket.service_id),
        )
    stmt = stmt.options(joinedload(Ticket.service)).order_by(*order).limit(limit).offset(offset)
    items = [ticket_json(row[0], row[1:] or (None, None)) for row in db.session.execute(stmt)]
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@api.get("/tickets/<int:ticket_id>")
def get_ticket(ticket_id):
    return ticket_json(lookup(Ticket, ticket_id))


def json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise BadRequest()
    return body


@api.post("/tickets")
def create_ticket():
    body = json_body()
    if body.keys() - {"name", "email", "student_id", "service_id"}:
        return problem(422, "Invalid ticket.", {"body": "Unexpected fields."})
    try:
        ticket, errors = join_queue(body)
    except JoinConflict as error:
        return problem(409, str(error))
    if errors:
        return problem(422, "Invalid ticket.", errors)
    return ticket_json(ticket), 201, {"Location": url_for("api.get_ticket", ticket_id=ticket.id)}


TRANSITIONS = {
    "waiting": {"called", "left"},
    "called": {"served", "no-show", "waiting"},
}


@api.patch("/tickets/<int:ticket_id>")
def update_ticket(ticket_id):
    body = json_body()
    status = body.get("status")
    if set(body) != {"status"} or not isinstance(status, str) or status not in STATUSES:
        return problem(422, "Invalid change.", {"status": "Provide one known ticket status."})
    ticket = lookup(Ticket, ticket_id, lock=True)
    if status not in TRANSITIONS.get(ticket.status, ()):
        return problem(409, f"Cannot go from {ticket.status} to {status}.")
    ticket.status = status
    if status == "called":
        ticket.called_at = func.now()
    elif status == "waiting":
        ticket.called_at = None
    db.session.commit()
    return ticket_json(ticket)


@api.delete("/tickets/<int:ticket_id>")
def delete_ticket(ticket_id):
    db.session.delete(lookup(Ticket, ticket_id, lock=True))
    db.session.commit()
    return "", 204


@api.post("/services/<int:service_id>/call-next")
def api_call_next(service_id):
    lookup(Service, service_id)
    ticket = call_next(service_id)
    if ticket is None:
        return problem(409, "No one is waiting for this service.")
    return ticket_json(ticket)


def arrival_json(ticket):
    return {"ticket_id": ticket.id, "service_id": ticket.service_id,
            "arrived_at": ticket.arrived_at.isoformat()}


@api.get("/arrivals")
def arrivals():
    limit, offset, service = pagination("service_id")
    stmt = db.select(Ticket).where(Ticket.arrived_at.is_not(None))
    if service is not None:
        stmt = stmt.filter_by(service_id=service)
    return page(stmt.order_by(Ticket.arrived_at.desc(), Ticket.id.desc()),
                arrival_json, limit, offset)


@api.post("/arrivals")
def confirm_arrival():
    body = json_body()
    key = body.get("ticket_id")
    if set(body) != {"ticket_id"} or type(key) is not int or not 0 < key <= 2147483647:
        return problem(422, "Invalid arrival.", {"ticket_id": "Use a positive integer."})
    ticket = lookup(Ticket, key, lock=True)
    error = record_arrival(ticket)
    if error:
        return problem(409, error)
    return arrival_json(ticket), 201, {"Location": url_for("api.get_ticket", ticket_id=key)}
