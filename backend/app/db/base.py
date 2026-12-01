"""SQLAlchemy declarative base class.

All ORM models must inherit from this Base class so SQLAlchemy can
track them and create the corresponding database tables.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass
