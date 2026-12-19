# RegistrarQueue API v1

Run Flask locally at `http://127.0.0.1:5000`. Routes accept JSON objects for ticket creation, status changes and arrival confirmation. Use `Content-Type: application/json`. IDs are positive integers. Timestamps are ISO 8601. All examples below are captured from the [Postman collection](week6/RegistrarQueue.postman_collection.json) run on synthetic records.

This is an unauthenticated course prototype. Only use test data. Student names, emails and student IDs are excluded from responses. Access controls are scheduled in [issue #5](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/5).

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| GET /api/v1/services | Active registrar services | 200 | 400 | FR-06 |
| GET /api/v1/tickets | Filter and page queue tickets | 200 | 400 | FR-08 |
| GET /api/v1/tickets/{id} | Read position and status | 200 | 404 | FR-02, FR-11 |
| POST /api/v1/tickets | Join an open service | 201 | 400, 409, 422 | FR-01, NFR-05 |
| PATCH /api/v1/tickets/{id} | Change status | 200 | 400, 404, 409, 422 | FR-03, FR-07 |
| DELETE /api/v1/tickets/{id} | Remove a mistaken ticket | 204 | 404 | FR-12 |
| POST /api/v1/services/{id}/call-next | Call oldest unlocked waiting ticket | 200 | 404, 409 | FR-03 |
| GET /api/v1/arrivals | List recorded check-ins | 200 | 400 | FR-04 |
| POST /api/v1/arrivals | Confirm arrival for a ticket | 201 | 400, 404, 409, 422 | FR-04 |

## Shared rules

Every list accepts integer `limit` (1 to 100, default 20) and `offset` (zero or greater, default 0). Unknown or repeated list parameters return 400. Lists include items, filtered total, limit and offset. All other routes have no query parameters. No request body is needed unless shown.

Errors contain numeric `status`, a `title` and optional field messages in `errors`. A malformed or non-object JSON body returns 400. Unknown API paths return 404, incorrect methods 405, conflicting operations 409 and invalid field values 422. Unexpected server errors roll back and return 500 without database details.

## Running the collection

Use a separate, freshly migrated and seeded development database with no other clients. Import the v2.1 JSON and run in order with base_url pointing at the test server. The collection selects the first open service, requires an empty waiting queue, creates a synthetic account and deletes its own test ticket at the end. The synthetic account remains for reuse. From a terminal with Newman installed, run:

```sh
newman run docs/week6/RegistrarQueue.postman_collection.json
```

## GET /api/v1/services

Active services ordered by name and ID. Closed services remain listed with is_open false.

**Success**

```http
GET /api/v1/services

HTTP 200 OK

{
  "items": [
    {
      "avg_minutes": null,
      "id": 2,
      "is_open": true,
      "name": "Academic Record Inquiry"
    },
    {
      "avg_minutes": null,
      "id": 3,
      "is_open": true,
      "name": "Document Request"
    },
    {
      "avg_minutes": null,
      "id": 1,
      "is_open": true,
      "name": "Enrollment Concern"
    }
  ],
  "limit": 20,
  "offset": 0,
  "total": 3
}
```

**Error**

```http
GET /api/v1/services?limit=0

HTTP 400 BAD REQUEST

{
  "status": 400,
  "title": "Bad Request"
}
```

## GET /api/v1/tickets

Optional status defaults to waiting. Other values are called, served, no-show and left. Optional service_id selects a service. Order is created_at then id. Position and in_line cover the whole waiting line for that service before pagination.

**Success**

```http
GET /api/v1/tickets?service_id=2&status=waiting&limit=5&offset=0

HTTP 200 OK

{
  "items": [
    {
      "arrived_at": null,
      "called_at": null,
      "created_at": "2026-12-19T06:38:18.084070+00:00",
      "id": 1,
      "in_line": 1,
      "position": 1,
      "service": "Academic Record Inquiry",
      "service_id": 2,
      "status": "waiting"
    }
  ],
  "limit": 5,
  "offset": 0,
  "total": 1
}
```

**Error**

```http
GET /api/v1/tickets?status=lost

HTTP 400 BAD REQUEST

{
  "status": 400,
  "title": "Unknown ticket status."
}
```

## GET /api/v1/tickets/{id}

Use the ticket ID in the path. Non-waiting tickets have null position and in_line.

**Success**

```http
GET /api/v1/tickets/1

HTTP 200 OK

{
  "arrived_at": null,
  "called_at": null,
  "created_at": "2026-12-19T06:38:18.084070+00:00",
  "id": 1,
  "in_line": 1,
  "position": 1,
  "service": "Academic Record Inquiry",
  "service_id": 2,
  "status": "waiting"
}
```

**Error**

```http
GET /api/v1/tickets/1

HTTP 404 NOT FOUND

{
  "status": 404,
  "title": "Not Found"
}
```

## POST /api/v1/tickets

Supply name (1–120), email (up to 254), student_id (1–24) and integer service_id. Use an active, open service. Reuse an email with its original student ID. Only one active ticket per student and service is allowed. Location points to the new ticket.

**Success**

```http
POST /api/v1/tickets
Content-Type: application/json

{"name":"Jad Demo","email":"jad-demo@example.org","student_id":"W6-DEMO","service_id":2}

HTTP 201 CREATED
Location: /api/v1/tickets/1

{
  "arrived_at": null,
  "called_at": null,
  "created_at": "2026-12-19T06:38:18.084070+00:00",
  "id": 1,
  "in_line": 1,
  "position": 1,
  "service": "Academic Record Inquiry",
  "service_id": 2,
  "status": "waiting"
}
```

**Error**

```http
POST /api/v1/tickets
Content-Type: application/json

{"email":"bad"}

HTTP 422 UNPROCESSABLE ENTITY

{
  "errors": {
    "email": "Enter a valid email address.",
    "name": "Enter your name (up to 120 characters).",
    "service_id": "Choose an active service.",
    "student_id": "Enter your student ID (up to 24 characters)."
  },
  "status": 422,
  "title": "Invalid ticket."
}
```

## PATCH /api/v1/tickets/{id}

Use the ticket ID and send only status. Waiting can become called or left. Called can become served, no-show or waiting. Requeueing clears the call time and preserves the join time. Terminal states have no outgoing transitions.

**Success**

```http
PATCH /api/v1/tickets/1
Content-Type: application/json

{"status":"served"}

HTTP 200 OK

{
  "arrived_at": "2026-12-19T06:38:18.843723+00:00",
  "called_at": "2026-12-19T06:38:19.188475+00:00",
  "created_at": "2026-12-19T06:38:18.084070+00:00",
  "id": 1,
  "in_line": null,
  "position": null,
  "service": "Academic Record Inquiry",
  "service_id": 2,
  "status": "served"
}
```

**Error**

```http
PATCH /api/v1/tickets/1
Content-Type: application/json

{"status":"served"}

HTTP 409 CONFLICT

{
  "status": 409,
  "title": "Cannot go from waiting to served."
}
```

## DELETE /api/v1/tickets/{id}

Use the ticket ID. This permanently removes the ticket and its arrival. Use PATCH to leave while retaining history.

**Success**

```http
DELETE /api/v1/tickets/1

HTTP 204 NO CONTENT

(empty body)
```

**Error**

```http
DELETE /api/v1/tickets/1

HTTP 404 NOT FOUND

{
  "status": 404,
  "title": "Not Found"
}
```

## POST /api/v1/services/{id}/call-next

Use the service ID. The oldest unlocked waiting row is called. All rows locked or an empty queue produces 409. No body required.

**Success**

```http
POST /api/v1/services/2/call-next

HTTP 200 OK

{
  "arrived_at": "2026-12-19T06:38:18.843723+00:00",
  "called_at": "2026-12-19T06:38:19.188475+00:00",
  "created_at": "2026-12-19T06:38:18.084070+00:00",
  "id": 1,
  "in_line": null,
  "position": null,
  "service": "Academic Record Inquiry",
  "service_id": 2,
  "status": "called"
}
```

**Error**

```http
POST /api/v1/services/2/call-next

HTTP 409 CONFLICT

{
  "status": 409,
  "title": "No one is waiting for this service."
}
```

## GET /api/v1/arrivals

Optional service_id restricts arrivals. Sorted by arrival time then ticket ID, newest first. Includes historical arrivals until their ticket is deleted.

**Success**

```http
GET /api/v1/arrivals?service_id=2

HTTP 200 OK

{
  "items": [
    {
      "arrived_at": "2026-12-19T06:38:18.843723+00:00",
      "service_id": 2,
      "ticket_id": 1
    }
  ],
  "limit": 20,
  "offset": 0,
  "total": 1
}
```

**Error**

```http
GET /api/v1/arrivals?offset=-1

HTTP 400 BAD REQUEST

{
  "status": 400,
  "title": "Bad Request"
}
```

## POST /api/v1/arrivals

Send ticket_id for a waiting or called student. Only one confirmation per ticket. Location points to the ticket containing the timestamp.

**Success**

```http
POST /api/v1/arrivals
Content-Type: application/json

{"ticket_id":1}

HTTP 201 CREATED
Location: /api/v1/tickets/1

{
  "arrived_at": "2026-12-19T06:38:18.843723+00:00",
  "service_id": 2,
  "ticket_id": 1
}
```

**Error**

```http
POST /api/v1/arrivals
Content-Type: application/json

{"ticket_id":true}

HTTP 422 UNPROCESSABLE ENTITY

{
  "errors": {
    "ticket_id": "Use a positive integer."
  },
  "status": 422,
  "title": "Invalid arrival."
}
```
