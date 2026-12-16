from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from main import (
    Base, engine, get_db, SchoolClass, Pathway,
    PathwayTrack, Subject, TrackSubject
)

router = APIRouter(tags=["Class Curriculum"])


class ClassTrackAssignment(Base):
    __tablename__ = "class_track_assignments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    class_id: Mapped[int] = mapped_column(
        ForeignKey("school_classes.id"), unique=True
    )
    track_id: Mapped[int] = mapped_column(
        ForeignKey("pathway_tracks.id")
    )


class ClassSubjectAllocation(Base):
    __tablename__ = "class_subject_allocations"

    __table_args__ = (
        UniqueConstraint("class_id", "subject_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    class_id: Mapped[int] = mapped_column(
        ForeignKey("school_classes.id")
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("subjects.id")
    )
    subject_type: Mapped[str] = mapped_column(String(20))


Base.metadata.create_all(bind=engine)


class ElectiveRequest(BaseModel):
    subject_code: str


@router.post("/classes/{class_id}/assign-track/{track_id}")
def assign_track(class_id: int, track_id: int, db=Depends(get_db)):
    school_class = db.get(SchoolClass, class_id)
    track = db.get(PathwayTrack, track_id)

    if not school_class:
        raise HTTPException(404, "Class not found")
    if not track:
        raise HTTPException(404, "Track not found")

    existing = db.query(ClassTrackAssignment).filter_by(
        class_id=class_id
    ).first()

    if existing and existing.track_id != track_id:
        raise HTTPException(
            409, "Class already has a different track."
        )

    if not existing:
        db.add(ClassTrackAssignment(
            class_id=class_id,
            track_id=track_id
        ))

    pathway = db.get(Pathway, track.pathway_id)
    if not pathway:
        raise HTTPException(404, "Pathway not found")

    math_code = "COR-001" if pathway.code == "STEM" else "ESS-001"

    compulsory = [
        "ENG-001",
        "KIS-001",
        "COM-001",
        math_code,
    ]

    for code in compulsory:
        subject = db.query(Subject).filter_by(
            subject_code=code
        ).first()

        if not subject:
            raise HTTPException(
                500, f"Required subject missing: {code}"
            )

        allocation = db.query(ClassSubjectAllocation).filter_by(
            class_id=class_id,
            subject_id=subject.id
        ).first()

        if allocation:
            allocation.subject_type = "compulsory"
        else:
            db.add(ClassSubjectAllocation(
                class_id=class_id,
                subject_id=subject.id,
                subject_type="compulsory"
            ))

    db.commit()

    return {
        "success": True,
        "class_id": class_id,
        "track_id": track_id,
        "track": track.name,
        "compulsory_subjects": compulsory,
        "message": "Track and compulsory subjects assigned."
    }


@router.post("/classes/{class_id}/electives")
def add_elective(
    class_id: int,
    request: ElectiveRequest,
    db=Depends(get_db)
):
    assignment = db.query(ClassTrackAssignment).filter_by(
        class_id=class_id
    ).first()

    if not assignment:
        raise HTTPException(
            400, "Assign a track to this class first."
        )

    subject = db.query(Subject).filter_by(
        subject_code=request.subject_code.strip().upper()
    ).first()

    if not subject:
        raise HTTPException(404, "Subject not found")

    allocations = db.query(ClassSubjectAllocation).filter_by(
        class_id=class_id
    ).all()

    if any(x.subject_id == subject.id for x in allocations):
        raise HTTPException(409, "Subject already assigned")

    electives = sum(
        x.subject_type == "elective" for x in allocations
    )

    if len(allocations) >= 7 or electives >= 3:
        raise HTTPException(
            400, "Maximum is 7 subjects: 4 compulsory + 3 electives."
        )

    eligible = db.query(TrackSubject).filter_by(
        track_id=assignment.track_id,
        subject_id=subject.id
    ).first()

    if not eligible:
        raise HTTPException(
            400, "Subject is not registered under this track."
        )

    db.add(ClassSubjectAllocation(
        class_id=class_id,
        subject_id=subject.id,
        subject_type="elective"
    ))
    db.commit()

    return {
        "success": True,
        "subject_code": subject.subject_code,
        "message": "Elective assigned."
    }


@router.get("/classes/{class_id}/curriculum")
def class_curriculum(class_id: int, db=Depends(get_db)):
    school_class = db.get(SchoolClass, class_id)

    if not school_class:
        raise HTTPException(404, "Class not found")

    assignment = db.query(ClassTrackAssignment).filter_by(
        class_id=class_id
    ).first()

    if not assignment:
        return {
            "class_id": class_id,
            "class_name": school_class.class_name,
            "track": None,
            "subjects": [],
            "total_subjects": 0,
            "complete": False
        }

    track = db.get(PathwayTrack, assignment.track_id)

    allocations = db.query(ClassSubjectAllocation).filter_by(
        class_id=class_id
    ).all()

    subjects = []
    for allocation in allocations:
        subject = db.get(Subject, allocation.subject_id)
        if subject:
            subjects.append({
                "code": subject.subject_code,
                "name": subject.subject_name,
                "type": allocation.subject_type
            })

    elective_count = sum(
        x["type"] == "elective" for x in subjects
    )

    return {
        "class_id": class_id,
        "class_name": school_class.class_name,
        "track": track.name if track else None,
        "subjects": subjects,
        "total_subjects": len(subjects),
        "electives": elective_count,
        "complete": len(subjects) == 7 and elective_count == 3
    }
