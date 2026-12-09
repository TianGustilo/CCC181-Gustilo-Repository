"""CCC181 Week 2: a "Hello, Flask" starter app.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
from flask import Flask, abort, flash, redirect, render_template, url_for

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
    # <int:ticket_id> only matches numbers, so /queue/abc returns 404.
    for position, t in enumerate(TICKETS, start=1):
        if t["number"] == ticket_id:
            return render_template("ticket.html", ticket=t, position=position)
    abort(404)  # no ticket with that number

@app.route("/join")
def join_form():
    return render_template("join.html")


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
