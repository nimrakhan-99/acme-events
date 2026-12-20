
"""Business logic and database operations."""
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas


class NotFoundError(Exception):
    """Raised when a requested record does not exist (becomes HTTP 404)."""


def create_event(db: Session, data: schemas.EventCreate) -> models.Event:
    """Create and save a new event."""
    event = models.Event(**data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_events(db: Session) -> list[models.Event]:
    """Return all events ordered by date."""
    query = select(models.Event).order_by(models.Event.event_date)
    return list(db.scalars(query).all())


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
