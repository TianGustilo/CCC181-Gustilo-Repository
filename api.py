"""Versioned registrar API. Keep student contact details out of responses."""
from flask import Blueprint, current_app, request, url_for
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from werkzeug.exceptions import HTTPException, BadRequest, NotFound

from models import Service, Ticket, db
from queries import queue_position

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
