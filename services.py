
"""Business logic and database operations."""
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas


class NotFoundError(Exception):
    """Raised when a requested record does not exist (becomes HTTP 404)."""


class ConflictError(Exception):
    """Raised when a request conflicts with business rules (becomes HTTP 409)."""


# ---------------- Events ----------------

def create_event(db: Session, data: schemas.EventCreate) -> models.Event:
    """Create and save a new event."""
    event = models.Event(**data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_events(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    title: str | None = None,
    event_date: date | None = None,
) -> list[models.Event]:
    """Return events with optional title/date filters and pagination."""
    query = select(models.Event)

    if title:
        query = query.where(models.Event.title.ilike(f"%{title}%"))

    if event_date:
        query = query.where(models.Event.event_date == event_date)

    query = query.order_by(models.Event.event_date, models.Event.id)

    return list(db.scalars(query.offset(skip).limit(limit)).all())


def get_event(db: Session, event_id: int) -> models.Event:
    """Return one event, or raise NotFoundError if it does not exist."""
    event = db.get(models.Event, event_id)

    if event is None:
        raise NotFoundError(f"Event {event_id} not found")

    return event


def update_event(
    db: Session, event_id: int, data: schemas.EventUpdate
) -> models.Event:
    """Replace the fields of an existing event."""
    event = get_event(db, event_id)

    if data.max_capacity < _count_registrations(db, event_id):
        raise ConflictError(
            "New capacity is lower than current registrations"
        )

    for field, value in data.model_dump().items():
        setattr(event, field, value)

    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    """Delete an event, or raise NotFoundError if it does not exist."""
    event = get_event(db, event_id)
    db.delete(event)
    db.commit()


# ---------------- Registrations ----------------

def _count_registrations(db: Session, event_id: int) -> int:
    """Return how many people are registered for an event."""
    return db.scalar(
        select(func.count(models.Registration.id)).where(
            models.Registration.event_id == event_id
        )
    )


def register_for_event(
    db: Session, event_id: int, data: schemas.RegistrationCreate
) -> models.Registration:
    """Register an employee for an event, enforcing the business rules."""
    event = get_event(db, event_id)
    email = data.employee_email.lower()

    already_registered = db.scalar(
        select(models.Registration).where(
            models.Registration.event_id == event_id,
            models.Registration.employee_email == email,
        )
    )

    if already_registered:
        raise ConflictError(
            "Employee is already registered for this event"
        )

    if _count_registrations(db, event_id) >= event.max_capacity:
        raise ConflictError("Event has reached its maximum capacity")

    registration = models.Registration(
        event_id=event_id,
        employee_name=data.employee_name,
        employee_email=email,
    )

    db.add(registration)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError(
            "Employee is already registered for this event"
        )

    db.refresh(registration)
    return registration


def list_registrations(
    db: Session,
    event_id: int,
    skip: int = 0,
    limit: int = 10,
) -> list[models.Registration]:
    """Return one page of registrations for an event."""
    get_event(db, event_id)

    query = (
        select(models.Registration)
        .where(models.Registration.event_id == event_id)
        .order_by(models.Registration.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(query).all())


def cancel_registration(db: Session, registration_id: int) -> None:
    """Delete a registration, or raise NotFoundError if it does not exist."""
    registration = db.get(models.Registration, registration_id)

    if registration is None:
        raise NotFoundError(
            f"Registration {registration_id} not found"
        )

    db.delete(registration)
    db.commit()
