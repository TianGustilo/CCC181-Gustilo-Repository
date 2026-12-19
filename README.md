# Virtual Registrar Queue System

The Virtual Registrar Queue System is a proposed web application for the MSU-IIT University Registrar that allows students to join a walk-in queue remotely and monitor their queue progress while authorized staff manage the queue. 

Local development uses Flask and PostgreSQL 17. Start Docker before setting up the database.

## Project structure

```
my-app/
├── app.py              # creates the app and defines routes
├── models.py           # users, services and tickets
├── compose.yaml        # local PostgreSQL service
├── migrations/         # database schema revisions
├── requirements.txt    # packages to rebuild the environment
├── .gitignore          # keeps .venv, caches and secrets out of Git
├── .venv/              # your virtual environment (not committed)
├── templates/          # Jinja2 HTML files for render_template()
│   ├── base.html       # shared layout
│   ├── index.html      # home page
│   ├── join.html       # join the queue
│   ├── staff.html      # staff dashboard
│   ├── services.html   # manage registrar services
│   └── ticket.html     # page for /queue/<ticket_id>
└── static/             # served at /static/...
    ├── css/style.css
    └── js/main.js
```


## 1. Set up the Python environment

```bash
# create (once per project)
python -m venv .venv

# activate (every new terminal)
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS/Linux

# install the packages
pip install -r requirements.txt
```

Your prompt shows `(.venv)` when the environment is active. Some systems use `python3` or `py` instead of `python`.
If PowerShell blocks the activate script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt.

If you add more packages later, record them with:

```bash
pip freeze > requirements.txt
```

## 2. Prepare the database

For a new setup, copy `.env.example` to `.env`. Set `POSTGRES_PASSWORD` and use the same password in `DATABASE_URL`. Keep an existing `.env` when upgrading.

Set `SECRET_KEY` in the ignored `.env` file to keep Flask sessions valid across restarts. Without it, each local process generates a new random key. Queue records stay in PostgreSQL.

```bash
docker compose up -d --wait
flask --app app db upgrade
```

For a new database, run `flask --app app seed` once to add the starting services.

## 3. Run the app

```bash
flask --app app run --debug
```

Open http://127.0.0.1:5000. With `--debug`, the server reloads every time you save a file. Never use debug mode in production.

The staff dashboard and service management pages are open without login in this local prototype. [Protect staff routes (Week 11) #5](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/5) tracks authentication and staff access checks for these pages and their actions.

Under [Manage services](http://127.0.0.1:5000/staff/services), enter the average service duration in minutes when adding or editing a service. Clearing **Open** pauses joins. Clearing **Active** hides the service from the join form and preserves its ticket history. Only services without tickets can be deleted.

## Week 6

Run `flask --app app db upgrade` to install the ticket indexes. Open [Reports](http://127.0.0.1:5000/staff/reports) for registrar activity by Manila join date, recorded waits to call and departures. See the [API reference](docs/api.md) for the nine endpoints and [Postman collection](docs/week6/RegistrarQueue.postman_collection.json). Run the collection on an empty, seeded test database. The service, ticket and arrival endpoints are open in this prototype.

## Requirements

See [docs/requirements.md](docs/requirements.md) for the system's functional and non-functional requirements.


### Everyday loop

```bash
git pull origin main     # before you start working
git status
git add <file>
git commit -m "Add join-queue form"
git push origin main     # when you have commits to share
```

