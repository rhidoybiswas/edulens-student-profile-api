
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


ProfileCategory = Literal[
    "skill",
    "interest",
    "experience",
    "goal"
]


class StudentUpdateRequest(BaseModel):
    note: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="A short note describing the student's update"
    )


class ProfileItemResponse(BaseModel):
    id: int
    category: ProfileCategory
    value: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UpdateHistoryResponse(BaseModel):
    id: int
    note: str
    changes: list[dict]
    created_at: datetime


class StudentProfileResponse(BaseModel):
    student_id: int
    profile: list[ProfileItemResponse]
    recent_updates: list[UpdateHistoryResponse]
