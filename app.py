"""CCC181 Week 2: a "Hello, Flask" starter app.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable

# Sample data for the demo. It lives in memory, so it resets every time the
# server restarts. A real app would save tickets in a database later.

SERVICES = [
    {"service_id": 1, "name": "Enrollment Concern"},
    {"service_id": 2, "name": "Academic Record Inquiry"},
    {"service_id": 3, "name": "Document Request"},
]

TICKETS = [
    {
        "number": 1,
        "student_id": "2023-0129",
        "first_name": "Alex",
        "family_name": "Santos",
        "service_id": 1,
        "status": "waiting",
    },
    {
        "number": 2,
        "student_id": "2024-0456",
        "first_name": "Jamie",
        "family_name": "Reyes",
        "service_id": 3,
        "status": "waiting",
    },
]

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

@app.route("/join")
def join_form():
    return render_template("join.html", services=SERVICES, form={}, errors={})


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    email = form.get("email", "").strip().lower()
    student_id = form.get("student_id", "").strip()
    service_id = form.get("service_id", type=int)

    errors = {}
    if not name:
        errors["name"] = "Enter your name."
    if "@" not in email:
        errors["email"] = "Enter a valid email address."
    if not student_id:
        errors["student_id"] = "Enter your student ID."
    if service_id not in [service["service_id"] for service in SERVICES]:
        errors["service_id"] = "Choose a service."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template(
            "join.html",
            services=SERVICES,
            form=form,
            errors=errors,
        ), 400

    number = TICKETS[-1]["number"] + 1 if TICKETS else 1
    TICKETS.append({
        "number": number,
        "name": name,
        "email": email,
        "student_id": student_id,
        "service_id": service_id,
        "status": "waiting",
    })
    flash(f"You joined the queue. Your ticket is #{number}.", "success")
    return redirect(url_for("ticket", ticket_id=number))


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


@app.route("/staff")
def staff_dashboard():
    return "Staff dashboard coming soon"


@app.route("/hello")
def hello():
    # The plain-string version from the Routes slide.
    return "Hello, CCC181!"


if __name__ == "__main__":
    # Lets you also start the app with: python app.py
    app.run(debug=True)
