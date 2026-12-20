
"""Pydantic schemas: validate requests and shape responses."""
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventBase(BaseModel):
    """Fields shared by the create, update and response schemas."""

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    event_date: date
    location: str = Field(min_length=1, max_length=200)
    max_capacity: int = Field(gt=0, description="Must be greater than zero")

    @field_validator("title", "location")
    @classmethod
    def not_blank(cls, value: str) -> str:
        """Reject text that contains only spaces, and trim extra spaces."""
        if not value.strip():
            raise ValueError("must not be empty")
        return value.strip()


class EventCreate(EventBase):
    """Request body for POST /events."""


class EventUpdate(EventBase):
    """Request body for PUT /events/{id} (replaces all fields)."""


class EventResponse(EventBase):
    """Event data returned to the client (adds the database id)."""

    id: int
    model_config = ConfigDict(from_attributes=True)
