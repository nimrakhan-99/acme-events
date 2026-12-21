"""Acme Corp Event Management API: application entry point."""
from datetime import date

from fastapi import Depends, FastAPI, Query, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

import models  # noqa: F401
import schemas
import services
from db import Base, engine, get_db

# Create the tables in PostgreSQL if they do not exist yet.
Base.metadata.create_all(bind=engine)

# Descriptions shown next to each group of endpoints in Swagger UI.
TAGS_METADATA = [
    {
        "name": "Events",
        "description": "Create, view, update and delete events.",
    },
    {
        "name": "Registrations",
        "description": "Register employees for events and manage registrations.",
    },
]

app = FastAPI(
    title="Acme Corp Event Management API",
    description=(
        "Internal API for Acme Corp to create events, register employees "
        "and track registrations.\n\n"
        "**Business rules:** an employee cannot register twice for the same "
        "event, and an event cannot exceed its maximum capacity."
    ),
    version="1.0.0",
    openapi_tags=TAGS_METADATA,
)

# Reusable error documentation.
NOT_FOUND = {
    404: {"model": schemas.ErrorResponse, "description": "Resource not found"}
}

CONFLICT = {
    409: {
        "model": schemas.ErrorResponse,
        "description": "Duplicate registration or capacity conflict",
    }
}


@app.exception_handler(services.NotFoundError)
async def not_found_handler(request: Request, exc: services.NotFoundError):
    """Turn a NotFoundError from the service layer into an HTTP 404."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(services.ConflictError)
async def conflict_handler(request: Request, exc: services.ConflictError):
    """Turn a ConflictError from the service layer into an HTTP 409."""
    return JSONResponse(status_code=409, content={"detail": str(exc)})


# ---------------- Events ----------------
@app.post(
    "/events",
    response_model=schemas.EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
    summary="Create a new event",
)
def create_event(data: schemas.EventCreate, db: Session = Depends(get_db)):
    """Create a new event. Title and location cannot be blank and the
    maximum capacity must be greater than zero."""
    return services.create_event(db, data)


@app.get(
    "/events",
    response_model=list[schemas.EventResponse],
    tags=["Events"],
    summary="List events",
)
def list_events(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum records to return"),
    title: str | None = Query(None, description="Search by title (partial match)"),
    event_date: date | None = Query(
        None, alias="date", description="Filter by date (YYYY-MM-DD)"
    ),
    db: Session = Depends(get_db),
):
    """Retrieve events, with optional title search, date filter and pagination."""
    return services.list_events(db, skip, limit, title, event_date)


@app.get(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    tags=["Events"],
    summary="Get one event",
    responses=NOT_FOUND,
)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Retrieve a single event by its ID."""
    return services.get_event(db, event_id)


@app.put(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    tags=["Events"],
    summary="Update an event",
    responses={**NOT_FOUND, **CONFLICT},
)
def update_event(
    event_id: int, data: schemas.EventUpdate, db: Session = Depends(get_db)
):
    """Replace all fields of an existing event. The new capacity cannot be
    lower than the number of people already registered (409)."""
    return services.update_event(db, event_id, data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Events"],
    summary="Delete an event",
    responses=NOT_FOUND,
)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event together with all of its registrations."""
    services.delete_event(db, event_id)


# ---------------- Registrations ----------------
@app.post(
    "/events/{event_id}/registrations",
    response_model=schemas.RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"],
    summary="Register an employee for an event",
    responses={**NOT_FOUND, **CONFLICT},
)
def register_for_event(
    event_id: int, data: schemas.RegistrationCreate, db: Session = Depends(get_db)
):
    """Register an employee for an event.

    - 404 if the event does not exist
    - 409 if the employee is already registered
    - 409 if the event has reached its maximum capacity
    """
    return services.register_for_event(db, event_id, data)


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[schemas.RegistrationResponse],
    tags=["Registrations"],
    summary="List registrations for an event",
    responses=NOT_FOUND,
)
def list_registrations(
    event_id: int,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum records to return"),
    db: Session = Depends(get_db),
):
    """View the registrations for an event, with pagination."""
    return services.list_registrations(db, event_id, skip, limit)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Registrations"],
    summary="Cancel a registration",
    responses=NOT_FOUND,
)
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    """Cancel a registration so the seat becomes available again."""
    services.cancel_registration(db, registration_id)