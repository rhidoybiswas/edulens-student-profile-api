
import json

from fastapi import FastAPI, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.database import Base, engine, get_db
from app.models import Student, ProfileItem, StudentUpdate
from app.schemas import (
    StudentUpdateRequest,
    ProfileItemResponse,
    UpdateHistoryResponse,
    StudentProfileResponse
)
from app.services.profile_extractor import extract_profile_data


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="EduLens Student Profile API",
    description="Convert student notes into structured profiles.",
    version="1.0.0"
)


def is_goal_replacement(note: str) -> bool:
    replacement_phrases = [
        "no longer",
        "instead",
        "changed my goal",
        "change my goal",
        "rather than",
        "don't want",
        "do not want",
        "now want"
    ]

    return any(
        phrase in note.lower()
        for phrase in replacement_phrases
    )


# --------------------------------------------------
# POST /students/{student_id}/updates
# --------------------------------------------------

@app.post("/students/{student_id}/updates")
def update_student_profile(
    request: StudentUpdateRequest,
    student_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):

    note = request.note.strip()

    if not note:
        raise HTTPException(
            status_code=400,
            detail="Note cannot be empty."
        )

    try:

        # --------------------------------------------------
        # Check for previously successful identical requests
        # --------------------------------------------------

        previous_updates = db.query(StudentUpdate).filter(
            StudentUpdate.student_id == student_id,
            StudentUpdate.note == note
        ).order_by(
            StudentUpdate.id.asc()
        ).all()

        for previous_update in previous_updates:

            previous_changes = json.loads(
                previous_update.changes or "[]"
            )

            if previous_changes:
                return {
                    "message": "Student profile updated successfully.",
                    "student_id": student_id,
                    "update_id": previous_update.id,
                    "changes": previous_changes
                }

        # --------------------------------------------------
        # Find or create student
        # --------------------------------------------------

        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if not student:
            student = Student(id=student_id)
            db.add(student)
            db.flush()

        # --------------------------------------------------
        # Extract profile information
        # --------------------------------------------------

        extracted_data = extract_profile_data(note)

        update_record = StudentUpdate(
            student_id=student_id,
            note=note,
            changes="[]"
        )

        db.add(update_record)
        db.flush()

        changes = []

        replace_goals = is_goal_replacement(note)

        category_mapping = {
            "skills": "skill",
            "interests": "interest",
            "experiences": "experience",
            "goals": "goal"
        }

        # --------------------------------------------------
        # Process extracted information
        # --------------------------------------------------

        for category, values in extracted_data.items():

            # Handle deactivated interests

            if category == "deactivated_interests":

                for value in values:

                    old_interest = db.query(ProfileItem).filter(
                        ProfileItem.student_id == student_id,
                        ProfileItem.category == "interest",
                        ProfileItem.status == "active",
                        func.lower(ProfileItem.value) == value.lower()
                    ).first()

                    if old_interest:

                        old_interest.status = "inactive"

                        changes.append({
                            "category": "interest",
                            "value": old_interest.value,
                            "action": "deactivated"
                        })

                continue

            # Handle regular categories

            item_category = category_mapping.get(category)

            if not item_category:
                continue

            for value in values:

                # Handle goal replacement

                if category == "goals" and replace_goals:

                    old_goals = db.query(ProfileItem).filter(
                        ProfileItem.student_id == student_id,
                        ProfileItem.category == "goal",
                        ProfileItem.status == "active",
                        func.lower(ProfileItem.value) != value.lower()
                    ).all()

                    for old_goal in old_goals:

                        old_goal.status = "inactive"

                        changes.append({
                            "category": "goal",
                            "value": old_goal.value,
                            "action": "deactivated"
                        })

                # Check existing profile item

                existing_item = db.query(ProfileItem).filter(
                    ProfileItem.student_id == student_id,
                    ProfileItem.category == item_category,
                    func.lower(ProfileItem.value) == value.lower()
                ).first()

                if existing_item:

                    if existing_item.status == "inactive":

                        existing_item.status = "active"
                        existing_item.source_update_id = update_record.id

                        changes.append({
                            "category": item_category,
                            "value": existing_item.value,
                            "action": "reactivated"
                        })

                    continue

                # Create new profile item

                profile_item = ProfileItem(
                    student_id=student_id,
                    category=item_category,
                    value=value,
                    status="active",
                    source_update_id=update_record.id
                )

                db.add(profile_item)

                changes.append({
                    "category": item_category,
                    "value": value,
                    "action": "added"
                })

        # --------------------------------------------------
        # Save update history
        # --------------------------------------------------

        update_record.changes = json.dumps(changes)

        db.commit()

        return {
            "message": "Student profile updated successfully.",
            "student_id": student_id,
            "update_id": update_record.id,
            "changes": changes
        }

    except Exception:
        db.rollback()
        raise


# --------------------------------------------------
# GET /students/{student_id}/profile
# --------------------------------------------------

@app.get(
    "/students/{student_id}/profile",
    response_model=StudentProfileResponse
)
def get_student_profile(
    student_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    profile_items = db.query(ProfileItem).filter(
        ProfileItem.student_id == student_id,
        ProfileItem.status == "active"
    ).order_by(
        ProfileItem.created_at.desc()
    ).all()

    update_records = db.query(StudentUpdate).filter(
        StudentUpdate.student_id == student_id
    ).order_by(
        desc(StudentUpdate.created_at)
    ).limit(10).all()

    return StudentProfileResponse(
        student_id=student_id,

        profile=[
            ProfileItemResponse.model_validate(item)
            for item in profile_items
        ],

        recent_updates=[
            UpdateHistoryResponse(
                id=update.id,
                note=update.note,
                changes=json.loads(update.changes or "[]"),
                created_at=update.created_at
            )
            for update in update_records
        ]
    )
