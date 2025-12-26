from sqlalchemy import Column, Text, TIMESTAMP, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func, text
from database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )

    title = Column(Text, nullable=False)
    description = Column(Text)

    category = Column(Text, nullable=False)
    priority = Column(Text, nullable=False)

    suggested_actions = Column(
        JSON,
        nullable=False,
        default=list
    )

    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
    )
