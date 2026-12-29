
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    profile_items = relationship(
        "ProfileItem",
        back_populates="student",
        cascade="all, delete-orphan"
    )

    updates = relationship(
        "StudentUpdate",
        back_populates="student",
        cascade="all, delete-orphan"
    )


class ProfileItem(Base):
    __tablename__ = "profile_items"

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "category",
            "value",
            name="uq_student_profile_item"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    category = Column(String(30), nullable=False)

    value = Column(String(255), nullable=False)

    status = Column(
        String(20),
        default="active",
        nullable=False
    )

    source_update_id = Column(
        Integer,
        ForeignKey("student_updates.id"),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False
    )

    student = relationship(
        "Student",
        back_populates="profile_items"
    )


class StudentUpdate(Base):
    __tablename__ = "student_updates"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    note = Column(Text, nullable=False)

    changes = Column(Text, nullable=False, default="[]")

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    student = relationship(
        "Student",
        back_populates="updates"
    )
