"""CCC181 Week 2: a "Hello, Flask" starter app.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
import os
import re
from datetime import timedelta, timezone

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate
from sqlalchemy import func, tuple_
from sqlalchemy.exc import IntegrityError

from models import Service, Ticket, User, db

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQLALCHEMY_ECHO") == "1"

db.init_app(app)
migrate = Migrate(app, db)


PH_TIME = timezone(timedelta(hours=8))  # Philippine time has no daylight saving


@app.template_filter("local")
def local_time(value):
    """Show a database time in Philippine time, e.g. Oct 26, 08:01 AM."""
    return value.astimezone(PH_TIME).strftime("%b %d, %I:%M %p") if value else ""


def all_services():
    return db.session.scalars(db.select(Service).order_by(Service.name)).all()


def active_services():
    stmt = db.select(Service).filter_by(active=True).order_by(Service.name)
    return db.session.scalars(stmt).all()


def people_ahead(t):
    """Count tickets still waiting for the same service that joined before t."""
    stmt = (
        db.select(func.count())
        .select_from(Ticket)
        .where(
            Ticket.service_id == t.service_id,
            Ticket.status == "waiting",
            tuple_(Ticket.created_at, Ticket.id) < tuple_(t.created_at, t.id),
        )
    )
    return db.session.scalar(stmt) 



@app.route("/")
def index():
    return render_template("index.html")


@app.get("/queue/<int:ticket_id>")
def ticket(ticket_id):
    t = db.get_or_404(Ticket, ticket_id)
    now_serving = db.session.scalar(
        db.select(Ticket)
        .where(Ticket.service_id == t.service_id, Ticket.status == "called")
        .order_by(Ticket.created_at, Ticket.id)
    )
    return render_template(
        "ticket.html",
        ticket=t,
        service=t.service,
        ahead=people_ahead(t),
        now_serving=now_serving,
    )


@app.get("/queue/<int:ticket_id>/status.json")
def ticket_status(ticket_id):
    t = db.get_or_404(Ticket, ticket_id)
    return {"status": t.status, "ahead": people_ahead(t)}


@app.get("/join")
def join_form():
    return render_template("join.html", services=active_services(), form={}, errors={})


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    email = form.get("email", "").strip().lower()
    student_id = form.get("student_id", "").strip()
    service_id = form.get("service_id", type=int)
    service = None
    if service_id is not None and 0 < service_id <= 2147483647:
        service = db.session.get(Service, service_id)

    errors = {}
    if not name:
        errors["name"] = "Enter your name."
    elif len(name) > 120:
        errors["name"] = "Enter your name (up to 120 characters)."
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+", email):
        errors["email"] = "Enter a valid email address."
    if not student_id:
        errors["student_id"] = "Enter your student ID."
    elif len(student_id) > 24:
        errors["student_id"] = "Enter your student ID (up to 24 characters)."
    if service is None or not service.active:
        errors["service_id"] = "Choose a service."
    elif not service.is_open:
        errors["service_id"] = "That service is currently closed."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template(
            "join.html",
            services=active_services(),
            form=form,
            errors=errors,
        ), 400

    user = db.session.scalar(db.select(User).filter_by(email=email))
    if user is None:
        user = User(name=name, email=email, student_id=student_id, role="student")
    elif user.role != "student":
        flash("Only student accounts can join the queue.", "danger")
        return render_template(
            "join.html",
            services=active_services(),
            form=form,
            errors={},
        ), 400

    ticket = Ticket(user=user, service=service)
    db.session.add(ticket)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("Something went wrong saving your ticket. Please try again.", "danger")
        return render_template(
            "join.html",
            services=active_services(),
            form=form,
            errors={},
        ), 409

    flash(f"You joined the queue. Your ticket is #{ticket.id}.", "success")
    return redirect(url_for("ticket", ticket_id=ticket.id))


@app.post("/queue/<int:ticket_id>/leave")
def leave_queue(ticket_id):
    t = db.get_or_404(Ticket, ticket_id, with_for_update=True)
    if t.status == "waiting":
        t.status = "left"  # soft delete: the row stays for reports
        db.session.commit()
        flash("You left the queue.", "info")
    else:
        flash("This ticket is no longer waiting, so it cannot leave the queue.", "warning")
        return redirect(url_for("ticket", ticket_id=ticket_id))
    return redirect(url_for("index"))


@app.post("/queue/<int:ticket_id>/arrive")
def confirm_arrival(ticket_id):
    t = db.get_or_404(Ticket, ticket_id)
    if t.status not in ("waiting", "called"):
        flash("Arrival can only be confirmed for an active ticket.", "warning")
    elif t.arrived_at is not None:
        flash("Arrival has already been confirmed.", "info")
    else:
        t.arrived_at = func.now()
        db.session.commit()
        flash(f"Arrival confirmed for ticket #{ticket_id}.", "success")
    return redirect(url_for("ticket", ticket_id=ticket_id))


@app.get("/staff")
def staff_dashboard():
    service_param = request.args.get("service_id")
    service_id = None
    if service_param:
        try:
            service_id = int(service_param)
        except ValueError:
            abort(400)
        if db.session.get(Service, service_id) is None:
            abort(404)

    stmt = (
        db.select(Ticket)
        .where(Ticket.status.in_(["waiting", "called"]))
        .order_by(Ticket.created_at, Ticket.id)
    )
    if service_id is not None:
        stmt = stmt.where(Ticket.service_id == service_id)

    queue = db.session.scalars(stmt).all()
    next_waiting = next((t for t in queue if t.status == "waiting"), None)
    return render_template(
        "staff.html",
        queue=queue,
        services=all_services(),
        selected=service_id,
        next_waiting=next_waiting,
    )


STAFF_ACTIONS = {"call": "called", "serve": "served", "no-show": "no-show"}


@app.post("/staff/tickets/<int:ticket_id>/<action>")
def staff_action(ticket_id, action):
    new_status = STAFF_ACTIONS.get(action)
    if new_status is None:
        abort(404)
    service_id = request.form.get("service_id", type=int)
    dashboard = url_for("staff_dashboard", service_id=service_id)
    if action == "call":
        stmt = db.select(Ticket).filter_by(status="waiting")
        if service_id is not None:
            stmt = stmt.filter_by(service_id=service_id)
        t = db.session.scalar(
            stmt.order_by(Ticket.created_at, Ticket.id).limit(1).with_for_update()
        )
        if t is None:
            flash("No one is waiting.", "info")
            return redirect(dashboard)
        if t.id != ticket_id:
            flash("The queue changed. Review the next ticket before calling.", "warning")
            return redirect(dashboard)
        t.called_at = func.now()
    else:
        t = db.get_or_404(Ticket, ticket_id, with_for_update=True)
        if t.status != "called":
            flash("Only called tickets can be marked served or no-show.", "warning")
            return redirect(dashboard)
    t.status = new_status
    db.session.commit()
    flash(f"Ticket #{ticket_id} marked {new_status}.", "info")

    return redirect(dashboard)


@app.post("/staff/tickets/<int:ticket_id>/delete")
def delete_ticket(ticket_id):
    t = db.get_or_404(Ticket, ticket_id)
    db.session.delete(t)  # hard delete: the row is gone for good
    db.session.commit()
    flash(f"Ticket #{ticket_id} was deleted.", "warning")
    return redirect(url_for("staff_dashboard"))


@app.get("/staff/services")
def services_list():
    return render_template("services.html", services=all_services())


def service_details():
    name = request.form.get("name", "").strip()
    minutes = request.form.get("avg_minutes", type=int)
    if not name or len(name) > 100:
        flash("Enter a service name (up to 100 characters).", "danger")
        return None
    if minutes is None or not 1 <= minutes <= 2147483647:
        flash("Enter a positive whole number of minutes.", "danger")
        return None
    return name, minutes, request.form.get("is_open") == "on"


@app.post("/staff/services")
def service_create():
    details = service_details()
    if not details:
        return redirect(url_for("services_list"))
    name, minutes, is_open = details
    db.session.add(Service(name=name, avg_minutes=minutes, is_open=is_open, active=True))
    try:
        db.session.commit()
        flash(f'Service "{name}" added.', "success")
    except IntegrityError:
        db.session.rollback()
        flash(f'A service named "{name}" already exists.', "danger")
    return redirect(url_for("services_list"))


@app.post("/staff/services/<int:service_id>/edit")
def service_edit(service_id):
    s = db.get_or_404(Service, service_id)
    details = service_details()
    if not details:
        return redirect(url_for("services_list"))
    s.name, s.avg_minutes, s.is_open = details
    name = s.name
    s.active = request.form.get("active") == "on"
    try:
        db.session.commit()
        flash(f'Service "{s.name}" updated.', "success")
    except IntegrityError:
        db.session.rollback()
        flash(f'A service named "{name}" already exists.', "danger")
    return redirect(url_for("services_list"))


@app.post("/staff/services/<int:service_id>/delete")
def service_delete(service_id):
    s = db.get_or_404(Service, service_id)
    if s.tickets:
        flash(f'"{s.name}" has tickets, so it cannot be deleted. Turn it off instead.', "danger")
        return redirect(url_for("services_list"))
    db.session.delete(s)
    db.session.commit()
    flash(f'Service "{s.name}" deleted.', "warning")
    return redirect(url_for("services_list"))


@app.route("/hello")
def hello():
    # The plain-string version from the Routes slide.
    return "Hello, CCC181!"


@app.cli.command("seed")
def seed():
    """Add the starting registration services if they are not there yet."""
    starting = [
        ("Enrollment Concern", True),
        ("Academic Record Inquiry", True),
        ("Document Request", True),
    ]
    for name, is_open in starting:
        exists = db.session.scalar(db.select(Service).filter_by(name=name))
        if exists is None:
            db.session.add(Service(name=name, is_open=is_open))
    db.session.commit()
    print("Services are ready.")


if __name__ == "__main__":
    # Lets you also start the app with: python app.py
    app.run(debug=True)
