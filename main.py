
"""Acme Corp Event Management API: application entry point."""
from datetime import date

from fastapi import Depends, FastAPI, Query, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

import models
import schemas
import services
from db import Base, engine, get_db

# Create the tables in PostgreSQL if they do not exist yet.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Acme Corp Event Management API",
    description="Create events, register employees and track registrations.",
    version="1.0.0",
)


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
)
def create_event(data: schemas.EventCreate, db: Session = Depends(get_db)):
    """Create a new event."""
    return services.create_event(db, data)


@app.get("/events", response_model=list[schemas.EventResponse], tags=["Events"])
def list_events(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum records to return"),
    title: str | None = Query(None, description="Search by title (partial match)"),
    event_date: date | None = Query(
        None, alias="date", description="Filter by date (YYYY-MM-DD)"
    ),
    db: Session = Depends(get_db),
):
    """Retrieve events with pagination, title search and date filter."""
    return services.list_events(db, skip, limit, title, event_date)


@app.get("/events/{event_id}", response_model=schemas.EventResponse, tags=["Events"])
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Retrieve one event by its ID."""
    return services.get_event(db, event_id)


@app.put("/events/{event_id}", response_model=schemas.EventResponse, tags=["Events"])
def update_event(
    event_id: int, data: schemas.EventUpdate, db: Session = Depends(get_db)
):
    """Update an existing event."""
    return services.update_event(db, event_id, data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Events"],
)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event."""
    services.delete_event(db, event_id)


# ---------------- Registrations ----------------

@app.post(
    "/events/{event_id}/registrations",
    response_model=schemas.RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"],
)
def register_for_event(
    event_id: int,
    data: schemas.RegistrationCreate,
    db: Session = Depends(get_db),
):
    """Register an employee for an event."""
    return services.register_for_event(db, event_id, data)


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[schemas.RegistrationResponse],
    tags=["Registrations"],
)
def list_registrations(
    event_id: int,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum records to return"),
    db: Session = Depends(get_db),
):
    """View registrations for an event, with pagination."""
    return services.list_registrations(db, event_id, skip, limit)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Registrations"],
)
def cancel_registration(
    registration_id: int, db: Session = Depends(get_db)
):
    """Cancel a registration."""
    services.cancel_registration(db, registration_id)
