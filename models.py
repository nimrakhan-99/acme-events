
"""SQLAlchemy models: each class is one database table."""
from datetime import date

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from db import Base


class Event(Base):
    """A corporate event that employees can register for."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    event_date: Mapped[date]
    location: Mapped[str] = mapped_column(String(200))
    max_capacity: Mapped[int]
