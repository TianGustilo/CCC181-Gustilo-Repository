"""CCC181 Week 2: a "Hello, Flask" starter app.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
import os

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from models import Service, Ticket, User, db

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQLALCHEMY_ECHO") == "1"

db.init_app(app)
migrate = Migrate(app, db)


def all_services():
    return db.session.scalars(db.select(Service).order_by(Service.name)).all() 
    # Equivalent to SQL Query: SELECT * FROM services ORDER BY name


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/queue/<int:ticket_id>")
def ticket(ticket_id):
    ticket_data = next((t for t in TICKETS if t["number"] == ticket_id), None)
    if ticket_data is None:
        abort(404)

    service = next(
        (s for s in SERVICES if s["service_id"] == ticket_data["service_id"]),
        None,
    )
    if service is None:
        abort(404)

    waiting_ahead = [
        t for t in TICKETS
        if t["service_id"] == ticket_data["service_id"]
        and t["status"] == "waiting"
        and t["number"] < ticket_data["number"]
    ]
    ahead = len(waiting_ahead)
    now_serving = next(
        (
            t
            for t in TICKETS
            if t["service_id"] == ticket_data["service_id"]
            and t["status"] == "called"
        ),
        None,
    )
    return render_template(
        "ticket.html",
        ticket=ticket_data,
        service=service,
        ahead=ahead,
        now_serving=now_serving,
    )


@app.get("/queue/<int:ticket_id>/status.json")
def ticket_status(ticket_id):
    ticket_data = next((t for t in TICKETS if t["number"] == ticket_id), None)
    if ticket_data is None:
        abort(404)

    ahead = sum(
        1
        for other_ticket in TICKETS
        if other_ticket["service_id"] == ticket_data["service_id"]
        and other_ticket["status"] == "waiting"
        and other_ticket["number"] < ticket_data["number"]
    )
    return {"status": ticket_data["status"], "ahead": ahead}


@app.get("/join")
def join_form():
    return render_template("join.html", services=all_services(), form={}, errors={})


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    email = form.get("email", "").strip().lower()
    student_id = form.get("student_id", "").strip()
    service_id = form.get("service_id", type=int)
    service = db.session.get(Service, service_id) if service_id else None

    errors = {}
    if not name:
        errors["name"] = "Enter your name."
    elif len(name) > 120:
        errors["name"] = "Enter your name (up to 120 characters)."
    if "@" not in email or len(email) > 254:
        errors["email"] = "Enter a valid email address."
    if not student_id:
        errors["student_id"] = "Enter your student ID."
    elif len(student_id) > 24:
        errors["student_id"] = "Enter your student ID (up to 24 characters)."
    if service is None:
        errors["service_id"] = "Choose a service."
    elif not service.is_open:
        errors["service_id"] = "That service is currently closed."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template(
            "join.html",
            services=all_services(),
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
            services=all_services(),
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
            services=all_services(),
            form=form,
            errors={},
        ), 409

    flash(f"You joined the queue. Your ticket is #{ticket.id}.", "success")
    return redirect(url_for("ticket", ticket_id=ticket.id))


@app.post("/queue/<int:ticket_id>/leave")
def leave_queue(ticket_id):
    ticket_data = next((t for t in TICKETS if t["number"] == ticket_id), None)
    if ticket_data is None:
        abort(404)

    if ticket_data["status"] != "waiting":
        flash("This ticket is no longer waiting, so it cannot leave the queue.", "warning")
        return redirect(url_for("ticket", ticket_id=ticket_id))

    ticket_data["status"] = "no-show"
    flash(f"Ticket #{ticket_id} has left the queue.", "success")
    return redirect(url_for("index"))


@app.post("/queue/<int:ticket_id>/arrive")
def confirm_arrival(ticket_id):
    ticket_data = next((t for t in TICKETS if t["number"] == ticket_id), None)
    if ticket_data is None:
        abort(404)

    if ticket_data["status"] not in ("waiting", "called"):
        flash("Arrival can only be confirmed for an active ticket.", "warning")
    elif ticket_data["arrived"]:
        flash("Arrival has already been confirmed.", "info")
    else:
        ticket_data["arrived"] = True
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
        if not any(s["service_id"] == service_id for s in SERVICES):
            abort(404)

    queue = sorted(
        (t for t in TICKETS if t["status"] in ("waiting", "called")),
        key=lambda t: t["number"],
    )
    if service_id is not None:
        queue = [t for t in queue if t["service_id"] == service_id]

    names = {s["service_id"]: s["name"] for s in SERVICES}
    next_waiting = next((t for t in queue if t["status"] == "waiting"), None)
    return render_template(
        "staff.html",
        queue=queue,
        services=SERVICES,
        names=names,
        selected=service_id,
        next_waiting=next_waiting,
    )


@app.post("/staff/tickets/<int:ticket_id>/<action>")
def staff_action(ticket_id, action):
    transitions = {
        "call": ("waiting", "called"),
        "serve": ("called", "served"),
        "no-show": ("called", "no-show"),
    }
    transition = transitions.get(action)
    ticket_data = next((t for t in TICKETS if t["number"] == ticket_id), None)
    if ticket_data is None or transition is None:
        abort(404)

    service_param = request.form.get("service_id")
    service_id = None
    if service_param:
        try:
            service_id = int(service_param)
        except ValueError:
            abort(400)
        if not any(s["service_id"] == service_id for s in SERVICES):
            abort(404)

    redirect_args = {}
    if service_id is not None:
        redirect_args["service_id"] = service_id

    expected_status, new_status = transition
    if ticket_data["status"] != expected_status:
        flash("That action is not available for this ticket's current status.", "warning")
        return redirect(url_for("staff_dashboard", **redirect_args))

    ticket_data["status"] = new_status
    flash(f"Ticket #{ticket_id} marked {new_status}.", "info")
    return redirect(url_for("staff_dashboard", **redirect_args))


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
