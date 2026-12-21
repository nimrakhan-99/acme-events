# Acme Corp Event Management API

A REST API for Acme Corp's internal event system. Employees can create and manage events, register for them, and cancel registrations.

Built with **FastAPI**, **PostgreSQL** and **SQLAlchemy**.

## Features

- Full CRUD for events
- Event registration with business rules (no duplicate registrations and capacity limit)
- Request validation with Pydantic
- Pagination using `skip` and `limit`
- Search events by title and date
- Interactive API documentation (Swagger UI)

## Project Structure

| File | Purpose |
|---|---|
| `db.py` | Database connection and session setup |
| `models.py` | SQLAlchemy database models |
| `schemas.py` | Pydantic validation and response schemas |
| `services.py` | Business logic and database operations |
| `main.py` | API endpoints and application entry point |

## Requirements

- Python 3.11 or newer
- PostgreSQL
- Git

## Installation

Clone the repository:

```bash
git clone https://github.com/nimrakhan-99/acme-events.git
cd acme-events
```

Create a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Database Configuration

1. Create a PostgreSQL database named `acme_events`.
2. Copy `.env.example` to `.env`.
3. Add your own database password in `.env`:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/acme_events
```

Never upload your `.env` file to GitHub.

The database tables are created automatically when the application starts.

## Running the Application

```bash
uvicorn main:app --reload
```

API URL: http://127.0.0.1:8000

Swagger UI: http://127.0.0.1:8000/docs

## API Endpoints

### Events

| Method | Endpoint | Description | Success |
|---|---|---|---|
| POST | `/events` | Create an event | 201 |
| GET | `/events` | List events | 200 |
| GET | `/events/{event_id}` | Get one event | 200 |
| PUT | `/events/{event_id}` | Update an event | 200 |
| DELETE | `/events/{event_id}` | Delete an event | 204 |

### Registrations

| Method | Endpoint | Description | Success |
|---|---|---|---|
| POST | `/events/{event_id}/registrations` | Register for an event | 201 |
| GET | `/events/{event_id}/registrations` | List registrations | 200 |
| DELETE | `/registrations/{registration_id}` | Cancel a registration | 204 |

### Query Examples

```text
GET /events?skip=0&limit=10
GET /events?title=Python
GET /events?date=2026-12-28
```

## Business Rules

- An employee cannot register twice for the same event using the same email.
- An event cannot accept registrations beyond its maximum capacity.
- Registering for a non-existent event returns 404.
- Duplicate registration returns 409.
- Full event registration returns 409.
- Invalid request data returns 422.

## HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Successful retrieval or update |
| 201 | Resource created |
| 204 | Successful deletion |
| 404 | Resource not found |
| 409 | Conflict (duplicate or capacity reached) |
| 422 | Invalid request data |

## Screenshots

Swagger UI and API testing screenshots are available in the `screenshots/` folder.

## AI Usage

AI assistance was used during development. Details are documented in [AI_USAGE.md](AI_USAGE.md).

## Author

Nimra Gul Zaman
