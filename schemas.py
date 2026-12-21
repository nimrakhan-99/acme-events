"""Pydantic schemas: validate requests and shape responses."""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ErrorResponse(BaseModel):
    """Standard error body returned with 404 and 409 responses."""

    detail: str = Field(examples=["Event 42 not found"])


# ---------------- Events ----------------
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

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Python Workshop",
                    "description": "Hands-on introduction to FastAPI",
                    "event_date": "2026-12-28",
                    "location": "Karachi Office, Conference Room A",
                    "max_capacity": 30,
                }
            ]
        }
    )


class EventUpdate(EventBase):
    """Request body for PUT /events/{id} (replaces all fields)."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Python Workshop (Advanced)",
                    "description": "Now covering async and testing",
                    "event_date": "2026-12-29",
                    "location": "Karachi Office, Conference Room B",
                    "max_capacity": 40,
                }
            ]
        }
    )


class EventResponse(EventBase):
    """Event data returned to the client (adds the database id)."""

    id: int
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Python Workshop",
                    "description": "Hands-on introduction to FastAPI",
                    "event_date": "2026-12-28",
                    "location": "Karachi Office, Conference Room A",
                    "max_capacity": 30,
                }
            ]
        },
    )


# ---------------- Registrations ----------------
class RegistrationCreate(BaseModel):
    """Request body for POST /events/{id}/registrations."""

    employee_name: str = Field(min_length=1, max_length=100)
    employee_email: EmailStr

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"employee_name": "Ali Khan", "employee_email": "ali.khan@acme.com"}
            ]
        }
    )

    @field_validator("employee_name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        """Reject names that contain only spaces."""
        if not value.strip():
            raise ValueError("must not be empty")
        return value.strip()


class RegistrationResponse(BaseModel):
    """Registration data returned to the client."""

    id: int
    event_id: int
    employee_name: str
    employee_email: EmailStr
    registered_at: datetime
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "event_id": 1,
                    "employee_name": "Ali Khan",
                    "employee_email": "ali.khan@acme.com",
                    "registered_at": "2026-12-20T10:30:00Z",
                }
            ]
        },
    )