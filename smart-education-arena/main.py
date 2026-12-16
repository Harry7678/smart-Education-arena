import re
from datetime import date, datetime, timezone
from typing import Generator, Literal

from fastapi import Body, Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    create_engine,
    select,
)
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

DATABASE_URL = "sqlite:///./sea.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


def utc_now() -> datetime:
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


def get_db() -> Generator[Session, None, None]:
    """Provide one database session per request."""
    with SessionLocal() as db:
        yield db


def commit_or_raise_conflict(db: Session, message: str = "A record with these details already exists.") -> None:
    """Commit changes and return a safe conflict response for uniqueness errors."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message,
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The database could not save this record.",
        ) from exc


# --------------------------------------------------
# 2. DATABASE TABLES
# --------------------------------------------------

class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    employee_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(150), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class AttendanceEvent(Base):
    __tablename__ = "attendance_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), index=True, nullable=False)
    sensor_id: Mapped[str] = mapped_column(String(50), nullable=False)
    event_type: Mapped[str] = mapped_column(String(10), nullable=False)
    classroom: Mapped[str] = mapped_column(String(100), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class NoiseEvent(Base):
    __tablename__ = "noise_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    sensor_id: Mapped[str] = mapped_column(String(50), nullable=False)
    classroom: Mapped[str] = mapped_column(String(100), nullable=False)
    noise_db: Mapped[float] = mapped_column(Float, nullable=False)
    threshold_db: Mapped[float] = mapped_column(Float, nullable=False)
    buzzer_activated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class SchoolClass(Base):
    __tablename__ = "school_classes"
    __table_args__ = (
        UniqueConstraint("class_name", "academic_year", name="uq_school_class_year"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    class_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    academic_year: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class Subject(Base):
    __tablename__ = "subjects"

    # Map the API's field names to the column names already in sea.db.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    subject_name: Mapped[str] = mapped_column("name", String(100), nullable=False, index=True)
    subject_code: Mapped[str] = mapped_column("code", String(30), unique=True, nullable=False, index=True)
    pathway: Mapped[str] = mapped_column(String(50), nullable=False, default="General")


class Classroom(Base):
    __tablename__ = "classrooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    admission_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    photo_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # classroom_id belongs to the existing classrooms feature. class_id is a
    # separate, optional link to school_classes for the new class-management feature.
    classroom_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    class_id: Mapped[int | None] = mapped_column(ForeignKey("school_classes.id"), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class TeacherAssignment(Base):
    __tablename__ = "teacher_assignments"
    __table_args__ = (
        UniqueConstraint("teacher_id", "class_id", "subject_id", name="uq_teacher_class_subject"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)



class Examination(Base):
    __tablename__ = "examinations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    exam_name: Mapped[str] = mapped_column(String(120), nullable=False)
    exam_type: Mapped[str] = mapped_column(String(20), nullable=False)
    academic_year: Mapped[str] = mapped_column(String(20), nullable=False)
    term: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    max_marks: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class ExaminationClassLink(Base):
    __tablename__ = "examination_classes"
    __table_args__ = (
        UniqueConstraint("examination_id", "class_id", name="uq_exam_class"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    examination_id: Mapped[int] = mapped_column(ForeignKey("examinations.id"), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False)


class ExaminationSubjectLink(Base):
    __tablename__ = "examination_subjects"
    __table_args__ = (
        UniqueConstraint("examination_id", "subject_id", name="uq_exam_subject"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    examination_id: Mapped[int] = mapped_column(ForeignKey("examinations.id"), nullable=False, index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False)


from auth.models import User
from auth.sessions import LoginSession
# Create missing tables without dropping or replacing existing data.

class TeacherSubjectQualification(Base):
    __tablename__ = "teacher_subject_qualifications"
    __table_args__ = (
        UniqueConstraint(
            "teacher_id", "subject_id",
            name="uq_teacher_subject_qualification",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id"), nullable=False, index=True
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("subjects.id"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )



class Pathway(Base):
    __tablename__ = "pathways"
    __table_args__ = (
        UniqueConstraint("code", name="uq_pathway_code"),
        UniqueConstraint("name", name="uq_pathway_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(30), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class PathwaySubject(Base):
    __tablename__ = "pathway_subjects"
    __table_args__ = (
        UniqueConstraint("pathway_id", "subject_id", name="uq_pathway_subject"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pathway_id: Mapped[int] = mapped_column(
        ForeignKey("pathways.id"), nullable=False, index=True
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("subjects.id"), nullable=False, index=True
    )
    subject_type: Mapped[str] = mapped_column(
        String(20), default="elective", nullable=False
    )




class PathwayTrack(Base):
    __tablename__ = "pathway_tracks"
    __table_args__ = (
        UniqueConstraint("pathway_id", "code", name="uq_pathway_track_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pathway_id: Mapped[int] = mapped_column(
        ForeignKey("pathways.id"), nullable=False, index=True
    )
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class TrackSubject(Base):
    __tablename__ = "track_subjects"
    __table_args__ = (
        UniqueConstraint("track_id", "subject_id", name="uq_track_subject"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    track_id: Mapped[int] = mapped_column(
        ForeignKey("pathway_tracks.id"), nullable=False, index=True
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("subjects.id"), nullable=False, index=True
    )
    subject_type: Mapped[str] = mapped_column(
        String(20), default="elective", nullable=False
    )


class SubjectCombination(Base):
    __tablename__ = "subject_combinations"
    __table_args__ = (
        UniqueConstraint("track_id", "code", name="uq_track_combination_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    track_id: Mapped[int] = mapped_column(
        ForeignKey("pathway_tracks.id"), nullable=False, index=True
    )
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    source_type: Mapped[str] = mapped_column(
        String(20), default="school", nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CombinationSubject(Base):
    __tablename__ = "combination_subjects"
    __table_args__ = (
        UniqueConstraint(
            "combination_id", "subject_id", name="uq_combination_subject"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    combination_id: Mapped[int] = mapped_column(
        ForeignKey("subject_combinations.id"), nullable=False, index=True
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("subjects.id"), nullable=False, index=True
    )
    subject_type: Mapped[str] = mapped_column(
        String(20), default="elective", nullable=False
    )




class TeacherLessonPlan(Base):
    __tablename__ = "teacher_lesson_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    plan_date: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    objectives: Mapped[str] = mapped_column(String(5000), nullable=False)
    activities: Mapped[str] = mapped_column(String(5000), nullable=False)
    resources: Mapped[str] = mapped_column(String(5000), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


# Teacher operational records (additive tables; existing school data is preserved).
class TeacherAttendanceRecord(Base):
    __tablename__ = "teacher_attendance_records"
    __table_args__ = (UniqueConstraint("teacher_id", "student_id", "attendance_date", name="uq_teacher_student_attendance_day"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False, index=True)
    attendance_date: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(12), nullable=False)
    remarks: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class TeacherAssessmentRecord(Base):
    __tablename__ = "teacher_assessment_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    assessment_date: Mapped[str] = mapped_column(String(10), nullable=False)
    max_marks: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class TeacherAssessmentMark(Base):
    __tablename__ = "teacher_assessment_marks"
    __table_args__ = (UniqueConstraint("assessment_id", "student_id", name="uq_teacher_assessment_student"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("teacher_assessment_records.id"), nullable=False, index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False, index=True)
    marks: Mapped[float] = mapped_column(Float, nullable=False)
    remarks: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class TeacherHomeworkRecord(Base):
    __tablename__ = "teacher_homework_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    instructions: Mapped[str] = mapped_column(String(5000), nullable=False)
    due_date: Mapped[str] = mapped_column(String(10), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


Base.metadata.create_all(bind=engine)

# Preserve existing teacher assignments as their initial qualifications.
with SessionLocal() as _qualification_db:
    _existing_pairs = _qualification_db.execute(
        select(
            TeacherAssignment.teacher_id,
            TeacherAssignment.subject_id,
        ).distinct()
    ).all()

    for _teacher_id, _subject_id in _existing_pairs:
        _qualification_exists = _qualification_db.scalar(
            select(TeacherSubjectQualification).where(
                TeacherSubjectQualification.teacher_id == _teacher_id,
                TeacherSubjectQualification.subject_id == _subject_id,
            )
        )
        if not _qualification_exists:
            _qualification_db.add(
                TeacherSubjectQualification(
                    teacher_id=_teacher_id,
                    subject_id=_subject_id,
                )
            )

    _qualification_db.commit()




def migrate_existing_database() -> None:
    """Add only the new optional class link; preserve existing student classroom links."""
    with engine.begin() as connection:
        columns = {
            row[1]
            for row in connection.exec_driver_sql('PRAGMA table_info("students")').fetchall()
        }
        if "class_id" not in columns:
            connection.exec_driver_sql(
                'ALTER TABLE students ADD COLUMN class_id INTEGER REFERENCES school_classes(id)'
            )


migrate_existing_database()


# --------------------------------------------------
# 3. API REQUEST AND RESPONSE SCHEMAS
# --------------------------------------------------

class TeacherCreate(BaseModel):
    employee_code: str = Field(min_length=1, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)
    email: str | None = Field(default=None, max_length=150)


class TeacherOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_code: str
    full_name: str
    email: str | None
    created_at: datetime


class AttendanceCreate(BaseModel):
    teacher_id: int = Field(gt=0)
    sensor_id: str = Field(min_length=1, max_length=50)
    event_type: Literal["entry", "exit"]
    classroom: str = Field(min_length=1, max_length=100)
    occurred_at: datetime | None = None


class AttendanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_id: int
    sensor_id: str
    event_type: str
    classroom: str
    occurred_at: datetime
    received_at: datetime


class NoiseCreate(BaseModel):
    sensor_id: str = Field(min_length=1, max_length=50)
    classroom: str = Field(min_length=1, max_length=100)
    noise_db: float = Field(ge=0, le=200)
    threshold_db: float = Field(gt=0, le=200)
    buzzer_activated: bool = False
    occurred_at: datetime | None = None


class NoiseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sensor_id: str
    classroom: str
    noise_db: float
    threshold_db: float
    buzzer_activated: bool
    occurred_at: datetime


class SchoolClassCreate(BaseModel):
    class_name: str = Field(min_length=1, max_length=50)
    academic_year: str = Field(min_length=1, max_length=20)


class SchoolClassOut(BaseModel):
    id: int
    class_name: str
    academic_year: str
    created_at: datetime


class SubjectCreate(BaseModel):
    subject_name: str = Field(min_length=1, max_length=100)
    subject_code: str | None = Field(default=None, max_length=30)


class SubjectOut(BaseModel):
    id: int
    subject_name: str
    subject_code: str
    pathway: str | None = None


class StudentCreate(BaseModel):
    admission_number: str | None = Field(default=None, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)
    class_id: int = Field(gt=0)


class StudentOut(BaseModel):
    id: int
    admission_number: str
    full_name: str
    class_id: int | None
    class_name: str | None
    academic_year: str | None
    created_at: datetime


class TeacherAssignmentCreate(BaseModel):
    teacher_id: int = Field(gt=0)
    class_id: int = Field(gt=0)
    subject_id: int = Field(gt=0)


class TeacherAssignmentOut(BaseModel):
    id: int
    teacher_id: int
    teacher_name: str
    class_id: int
    class_name: str
    subject_id: int
    subject_name: str
    created_at: datetime





class TeacherQualificationCreate(BaseModel):
    teacher_id: int = Field(gt=0)
    subject_id: int = Field(gt=0)


class TeacherQualificationOut(BaseModel):
    id: int
    teacher_id: int
    teacher_name: str
    subject_id: int
    subject_name: str
    subject_code: str
    created_at: datetime


class ExaminationCreate(BaseModel):
    exam_name: str = Field(min_length=2, max_length=120)
    exam_type: Literal["cat", "main", "revision"]
    academic_year: str = Field(min_length=4, max_length=20)
    term: int = Field(ge=1, le=3)
    start_date: date
    end_date: date
    max_marks: float = Field(gt=0, le=10000)
    class_ids: list[int] = Field(min_length=1)
    subject_ids: list[int] = Field(min_length=1)


class ExaminationOut(BaseModel):
    id: int
    exam_name: str
    exam_type: str
    academic_year: str
    term: int
    start_date: date
    end_date: date
    max_marks: float
    status: str
    class_ids: list[int]
    subject_ids: list[int]
    created_by: int
    created_at: datetime


# --------------------------------------------------
# 4. CREATE THE SEA API
# --------------------------------------------------

app =  FastAPI(
    title="Smart Education Arena API",
    description="Backend for teacher attendance, classroom monitoring, classes, subjects, students, and teacher assignments.",
    version="0.2.0",
)

from auth.routes import get_current_user, router as auth_router

app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)



class PathwayCreate(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)


class PathwayOut(BaseModel):
    id: int
    code: str
    name: str
    description: str | None
    is_active: bool


class PathwaySubjectCreate(BaseModel):
    subject_id: int = Field(gt=0)
    subject_type: Literal["core", "elective", "optional"] = "elective"


class PathwaySubjectOut(BaseModel):
    pathway_id: int
    subject_id: int
    subject_name: str
    subject_code: str
    subject_type: str


@app.post("/pathways", response_model=PathwayOut, status_code=status.HTTP_201_CREATED)
def create_pathway(data: PathwayCreate, db: Session = Depends(get_db)):
    code = data.code.strip().upper()
    name = data.name.strip()

    if not code or not name:
        raise HTTPException(status_code=400, detail="Pathway code and name are required.")

    existing = db.scalar(
        select(Pathway).where(
            (Pathway.code == code) | (Pathway.name == name)
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="Pathway code or name already exists.")

    item = Pathway(
        code=code,
        name=name,
        description=data.description.strip() if data.description else None,
    )
    db.add(item)
    commit_or_raise_conflict(db, "Pathway code or name already exists.")
    db.refresh(item)
    return item


@app.get("/pathways", response_model=list[PathwayOut])
def list_pathways(db: Session = Depends(get_db)):
    return db.scalars(select(Pathway).order_by(Pathway.name)).all()


@app.post(
    "/pathways/{pathway_id}/subjects",
    response_model=PathwaySubjectOut,
    status_code=status.HTTP_201_CREATED,
)
def add_pathway_subject(
    pathway_id: int,
    data: PathwaySubjectCreate,
    db: Session = Depends(get_db),
):
    pathway = db.get(Pathway, pathway_id)
    if not pathway:
        raise HTTPException(status_code=404, detail="Pathway not found.")

    subject = db.get(Subject, data.subject_id)
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found.")

    existing = db.scalar(
        select(PathwaySubject).where(
            PathwaySubject.pathway_id == pathway_id,
            PathwaySubject.subject_id == data.subject_id,
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="Subject is already linked to this pathway.")

    link = PathwaySubject(
        pathway_id=pathway_id,
        subject_id=data.subject_id,
        subject_type=data.subject_type,
    )
    db.add(link)
    commit_or_raise_conflict(db, "This subject is already linked to the pathway.")

    return {
        "pathway_id": pathway_id,
        "subject_id": subject.id,
        "subject_name": subject.subject_name,
        "subject_code": subject.subject_code,
        "subject_type": link.subject_type,
    }


@app.get(
    "/pathways/{pathway_id}/subjects",
    response_model=list[PathwaySubjectOut],
)
def list_pathway_subjects(pathway_id: int, db: Session = Depends(get_db)):
    if not db.get(Pathway, pathway_id):
        raise HTTPException(status_code=404, detail="Pathway not found.")

    rows = db.execute(
        select(PathwaySubject, Subject)
        .join(Subject, Subject.id == PathwaySubject.subject_id)
        .where(PathwaySubject.pathway_id == pathway_id)
        .order_by(Subject.subject_name)
    ).all()

    return [
        {
            "pathway_id": link.pathway_id,
            "subject_id": subject.id,
            "subject_name": subject.subject_name,
            "subject_code": subject.subject_code,
            "subject_type": link.subject_type,
        }
        for link, subject in rows
    ]


@app.get("/")
def home():
    return {
        "system": "Smart Education Arena",
        "status": "running",
        "version": app.version,
    }


@app.get("/health")
def health(db: Session = Depends(get_db)):
    # Verify the database can execute a lightweight query.
    db.execute(select(1))
    return {"status": "healthy", "database": "connected"}


# --------------------------------------------------
# 5. TEACHER ENDPOINTS
# --------------------------------------------------

@app.post("/teachers", response_model=TeacherOut, status_code=status.HTTP_201_CREATED)
def create_teacher(teacher: TeacherCreate, db: Session = Depends(get_db)):
    employee_code = teacher.employee_code.strip()
    full_name = teacher.full_name.strip()
    email = teacher.email.strip() if teacher.email else None

    if not employee_code or len(full_name) < 2:
        raise HTTPException(status_code=400, detail="Employee code and full name are required.")

    existing = db.scalar(select(Teacher).where(Teacher.employee_code == employee_code))
    if existing:
        raise HTTPException(status_code=409, detail="This employee code already exists.")

    record = Teacher(employee_code=employee_code, full_name=full_name, email=email)
    db.add(record)
    commit_or_raise_conflict(db, "This employee code already exists.")
    db.refresh(record)
    return record


@app.get("/teachers", response_model=list[TeacherOut])
def list_teachers(db: Session = Depends(get_db)):
    return db.scalars(select(Teacher).order_by(Teacher.full_name)).all()


# --------------------------------------------------
# 6. HARDWARE ATTENDANCE ENDPOINTS
# --------------------------------------------------

@app.post("/hardware/attendance", response_model=AttendanceOut, status_code=status.HTTP_201_CREATED)
def record_attendance(event: AttendanceCreate, db: Session = Depends(get_db)):
    teacher = db.get(Teacher, event.teacher_id)
    if teacher is None:
        raise HTTPException(status_code=404, detail="Teacher not found. Register the teacher first.")

    occurred_at = event.occurred_at or utc_now()
    record = AttendanceEvent(
        teacher_id=event.teacher_id,
        sensor_id=event.sensor_id.strip(),
        event_type=event.event_type,
        classroom=event.classroom.strip(),
        occurred_at=occurred_at,
        received_at=utc_now(),
    )
    db.add(record)
    commit_or_raise_conflict(db)
    db.refresh(record)
    return record


@app.get("/hardware/attendance", response_model=list[AttendanceOut])
def list_attendance(db: Session = Depends(get_db)):
    return db.scalars(select(AttendanceEvent).order_by(AttendanceEvent.received_at.desc())).all()


# --------------------------------------------------
# 7. CLASSROOM NOISE ENDPOINTS
# --------------------------------------------------

@app.post("/hardware/noise", response_model=NoiseOut, status_code=status.HTTP_201_CREATED)
def record_noise(event: NoiseCreate, db: Session = Depends(get_db)):
    # Record buzzer activation only when the sensor reports it AND
    # the measured noise meets/exceeds the configured threshold.
    buzzer_activated = event.buzzer_activated and event.noise_db >= event.threshold_db

    record = NoiseEvent(
        sensor_id=event.sensor_id.strip(),
        classroom=event.classroom.strip(),
        noise_db=event.noise_db,
        threshold_db=event.threshold_db,
        buzzer_activated=buzzer_activated,
        occurred_at=event.occurred_at or utc_now(),
    )
    db.add(record)
    commit_or_raise_conflict(db)
    db.refresh(record)
    return record


@app.get("/hardware/noise", response_model=list[NoiseOut])
def list_noise_events(db: Session = Depends(get_db)):
    return db.scalars(select(NoiseEvent).order_by(NoiseEvent.occurred_at.desc())).all()


# --------------------------------------------------
# 8. SCHOOL CLASSES
# --------------------------------------------------

@app.post("/classes", response_model=SchoolClassOut, status_code=status.HTTP_201_CREATED)
def create_class(data: SchoolClassCreate, db: Session = Depends(get_db)):
    name = data.class_name.strip()
    year = data.academic_year.strip()
    if not name or not year:
        raise HTTPException(status_code=400, detail="Class name and academic year are required.")

    existing = db.scalar(
        select(SchoolClass).where(
            SchoolClass.class_name == name,
            SchoolClass.academic_year == year,
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="This class already exists for that academic year.")

    item = SchoolClass(class_name=name, academic_year=year)
    db.add(item)
    commit_or_raise_conflict(db, "This class already exists for that academic year.")
    db.refresh(item)
    return item


@app.get("/classes", response_model=list[SchoolClassOut])
def list_classes(db: Session = Depends(get_db)):
    return db.scalars(
        select(SchoolClass).order_by(SchoolClass.academic_year.desc(), SchoolClass.class_name)
    ).all()



# --------------------------------------------------
# 9. SUBJECTS
# --------------------------------------------------

def generate_subject_code(db: Session, subject_name: str) -> str:
    """Generate the next unused code, e.g. MAT-001."""
    prefix = re.sub(r"[^A-Z0-9]", "", subject_name.upper())[:3] or "SUB"
    number = 1

    while True:
        candidate = f"{prefix}-{number:03d}"
        exists = db.scalar(
            select(Subject.id).where(Subject.subject_code == candidate)
        )
        if exists is None:
            return candidate
        number += 1


@app.post("/subjects", response_model=SubjectOut, status_code=status.HTTP_201_CREATED)
def create_subject(data: SubjectCreate, db: Session = Depends(get_db)):
    name = data.subject_name.strip()

    if not name:
        raise HTTPException(status_code=400, detail="Subject name is required.")

    code = (data.subject_code or "").strip().upper()
    if not code:
        code = generate_subject_code(db, name)

    existing = db.scalar(select(Subject).where(Subject.subject_code == code))
    if existing:
        raise HTTPException(status_code=409, detail="That subject code already exists.")

    item = Subject(subject_name=name, subject_code=code)
    db.add(item)
    commit_or_raise_conflict(db, "That subject code already exists.")
    db.refresh(item)
    return item


@app.get("/subjects", response_model=list[SubjectOut])
def list_subjects(db: Session = Depends(get_db)):
    return db.scalars(select(Subject).order_by(Subject.subject_name)).all()


@app.get("/subjects", response_model=list[SubjectOut])
def list_subjects(db: Session = Depends(get_db)):
    return db.scalars(select(Subject).order_by(Subject.subject_name)).all()



# --------------------------------------------------
# 10. STUDENTS
# --------------------------------------------------

def generate_admission_number(db: Session) -> str:
    """Generate the next unused SEA admission number for the current year."""
    year = datetime.now(timezone.utc).year
    number = 1

    while True:
        candidate = f"SEA-{year}-{number:04d}"
        exists = db.scalar(
            select(Student.id).where(Student.admission_number == candidate)
        )
        if exists is None:
            return candidate
        number += 1


@app.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(data: StudentCreate, db: Session = Depends(get_db)):
    name = data.full_name.strip()

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Student name is required.")

    school_class = db.get(SchoolClass, data.class_id)
    if school_class is None:
        raise HTTPException(status_code=404, detail="Class not found. Create the class first.")

    admission = (data.admission_number or "").strip()
    if not admission:
        admission = generate_admission_number(db)

    existing = db.scalar(
        select(Student).where(Student.admission_number == admission)
    )
    if existing:
        raise HTTPException(status_code=409, detail="That admission number already exists.")

    classroom = db.scalar(
        select(Classroom).where(Classroom.name == school_class.class_name)
    )

    if classroom is None:
        classroom = Classroom(name=school_class.class_name)
        db.add(classroom)
        db.flush()

    item = Student(
        admission_number=admission,
        full_name=name,
        classroom_id=classroom.id,
        class_id=data.class_id,
    )
    db.add(item)
    commit_or_raise_conflict(db, "That admission number already exists.")
    db.refresh(item)

    return StudentOut(
        id=item.id,
        admission_number=item.admission_number,
        full_name=item.full_name,
        class_id=item.class_id,
        class_name=school_class.class_name,
        academic_year=school_class.academic_year,
        created_at=item.created_at,
    )


@app.get("/students", response_model=list[StudentOut])
def list_students(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Student, SchoolClass)
        .outerjoin(SchoolClass, Student.class_id == SchoolClass.id)
        .order_by(Student.full_name)
    ).all()

    return [
        StudentOut(
            id=student.id,
            admission_number=student.admission_number,
            full_name=student.full_name,
            class_id=student.class_id,
            class_name=school_class.class_name if school_class else None,
            academic_year=school_class.academic_year if school_class else None,
            created_at=student.created_at,
        )
        for student, school_class in rows
    ]


# --------------------------------------------------
# 11. TEACHER ASSIGNMENTS
# --------------------------------------------------

@app.post(
    "/teacher-assignments",
    response_model=TeacherAssignmentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_teacher_assignment(data: TeacherAssignmentCreate, db: Session = Depends(get_db)):
    teacher = db.get(Teacher, data.teacher_id)
    school_class = db.get(SchoolClass, data.class_id)
    subject = db.get(Subject, data.subject_id)

    if teacher is None:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    if school_class is None:
        raise HTTPException(status_code=404, detail="Class not found.")
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found.")

    qualification = db.scalar(
        select(TeacherSubjectQualification).where(
            TeacherSubjectQualification.teacher_id == data.teacher_id,
            TeacherSubjectQualification.subject_id == data.subject_id,
        )
    )
    if qualification is None:
        raise HTTPException(
            status_code=400,
            detail="Teacher is not qualified to teach this subject.",
        )

    existing = db.scalar(
        select(TeacherAssignment).where(
            TeacherAssignment.teacher_id == data.teacher_id,
            TeacherAssignment.class_id == data.class_id,
            TeacherAssignment.subject_id == data.subject_id,
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="This teacher assignment already exists.")

    item = TeacherAssignment(
        teacher_id=data.teacher_id,
        class_id=data.class_id,
        subject_id=data.subject_id,
    )
    db.add(item)
    commit_or_raise_conflict(db, "This teacher assignment already exists.")
    db.refresh(item)

    return TeacherAssignmentOut(
        id=item.id,
        teacher_id=teacher.id,
        teacher_name=teacher.full_name,
        class_id=school_class.id,
        class_name=school_class.class_name,
        subject_id=subject.id,
        subject_name=subject.subject_name,
        created_at=item.created_at,
    )


@app.get("/teacher-assignments", response_model=list[TeacherAssignmentOut])
def list_teacher_assignments(db: Session = Depends(get_db)):
    rows = db.execute(
        select(TeacherAssignment, Teacher, SchoolClass, Subject)
        .join(Teacher, TeacherAssignment.teacher_id == Teacher.id)
        .join(SchoolClass, TeacherAssignment.class_id == SchoolClass.id)
        .join(Subject, TeacherAssignment.subject_id == Subject.id)
        .order_by(TeacherAssignment.id.desc())
    ).all()

    return [
        TeacherAssignmentOut(
            id=assignment.id,
            teacher_id=teacher.id,
            teacher_name=teacher.full_name,
            class_id=school_class.id,
            class_name=school_class.class_name,
            subject_id=subject.id,
            subject_name=subject.subject_name,
            created_at=assignment.created_at,
        )
        for assignment, teacher, school_class, subject in rows
    ]


# --------------------------------------------------
# 12. EXAMINATION MANAGEMENT
# --------------------------------------------------

EXAM_MANAGEMENT_ROLES = {
    "hod",
    "hod_academics",
    "principal",
    "system_admin",
}


def require_exam_management(user: User):
    if user.role not in EXAM_MANAGEMENT_ROLES:
        raise HTTPException(
            status_code=403,
            detail="HOD Academics or authorised management access required.",
        )


def examination_response(exam: Examination, db: Session):
    class_ids = db.scalars(
        select(ExaminationClassLink.class_id).where(
            ExaminationClassLink.examination_id == exam.id
        )
    ).all()

    subject_ids = db.scalars(
        select(ExaminationSubjectLink.subject_id).where(
            ExaminationSubjectLink.examination_id == exam.id
        )
    ).all()

    return ExaminationOut(
        id=exam.id,
        exam_name=exam.exam_name,
        exam_type=exam.exam_type,
        academic_year=exam.academic_year,
        term=exam.term,
        start_date=exam.start_date,
        end_date=exam.end_date,
        max_marks=exam.max_marks,
        status=exam.status,
        class_ids=list(class_ids),
        subject_ids=list(subject_ids),
        created_by=exam.created_by,
        created_at=exam.created_at,
    )


@app.post(
    "/examinations",
    response_model=ExaminationOut,
    status_code=status.HTTP_201_CREATED,
)
def create_examination(
    data: ExaminationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    require_exam_management(user)

    name = data.exam_name.strip()
    year = data.academic_year.strip()

    if not name or not year:
        raise HTTPException(status_code=400, detail="Exam name and academic year are required.")

    if data.start_date > data.end_date:
        raise HTTPException(status_code=400, detail="End date cannot be before start date.")

    if len(set(data.class_ids)) != len(data.class_ids):
        raise HTTPException(status_code=400, detail="Duplicate class selections are not allowed.")

    if len(set(data.subject_ids)) != len(data.subject_ids):
        raise HTTPException(status_code=400, detail="Duplicate subject selections are not allowed.")

    classes = db.scalars(
        select(SchoolClass).where(SchoolClass.id.in_(data.class_ids))
    ).all()

    if len(classes) != len(data.class_ids):
        raise HTTPException(status_code=404, detail="One or more selected classes do not exist.")

    if any(school_class.academic_year != year for school_class in classes):
        raise HTTPException(
            status_code=400,
            detail="Every selected class must belong to the examination academic year.",
        )

    subjects = db.scalars(
        select(Subject).where(Subject.id.in_(data.subject_ids))
    ).all()

    if len(subjects) != len(data.subject_ids):
        raise HTTPException(status_code=404, detail="One or more selected subjects do not exist.")

    exam = Examination(
        exam_name=name,
        exam_type=data.exam_type,
        academic_year=year,
        term=data.term,
        start_date=data.start_date,
        end_date=data.end_date,
        max_marks=data.max_marks,
        status="draft",
        created_by=user.id,
    )

    db.add(exam)
    db.flush()

    for class_id in data.class_ids:
        db.add(ExaminationClassLink(examination_id=exam.id, class_id=class_id))

    for subject_id in data.subject_ids:
        db.add(ExaminationSubjectLink(examination_id=exam.id, subject_id=subject_id))

    commit_or_raise_conflict(db, "This examination could not be saved.")
    db.refresh(exam)

    return examination_response(exam, db)


@app.get("/examinations", response_model=list[ExaminationOut])
def list_examinations(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    require_exam_management(user)

    exams = db.scalars(
        select(Examination).order_by(
            Examination.academic_year.desc(),
            Examination.term.desc(),
            Examination.start_date.desc(),
        )
    ).all()

    return [examination_response(exam, db) for exam in exams]


# --------------------------------------------------
# TEACHER SUBJECT QUALIFICATIONS
# --------------------------------------------------

@app.post(
    "/teacher-qualifications",
    response_model=TeacherQualificationOut,
    status_code=status.HTTP_201_CREATED,
)
def create_teacher_qualification(
    data: TeacherQualificationCreate,
    db: Session = Depends(get_db),
):
    teacher = db.get(Teacher, data.teacher_id)
    subject = db.get(Subject, data.subject_id)

    if teacher is None:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found.")

    existing = db.scalar(
        select(TeacherSubjectQualification).where(
            TeacherSubjectQualification.teacher_id == data.teacher_id,
            TeacherSubjectQualification.subject_id == data.subject_id,
        )
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="Teacher is already qualified in this subject.",
        )

    current_subjects = db.execute(
        select(Subject.subject_code)
        .join(
            TeacherSubjectQualification,
            TeacherSubjectQualification.subject_id == Subject.id,
        )
        .where(
            TeacherSubjectQualification.teacher_id == data.teacher_id
        )
    ).scalars().all()

    if len(current_subjects) >= 2:
        raise HTTPException(
            status_code=400,
            detail="A teacher may be qualified in a maximum of 2 subjects.",
        )

    english_literature_codes = {"ENG-001", "LIT-001"}
    current_has_english_literature = any(
        code.upper() in english_literature_codes
        for code in current_subjects
    )
    new_is_english_literature = (
        subject.subject_code.upper() in english_literature_codes
    )

    if current_has_english_literature and not new_is_english_literature:
        raise HTTPException(
            status_code=400,
            detail="English/Literature teachers may only teach English or Literature.",
        )

    if new_is_english_literature and any(
        code.upper() not in english_literature_codes
        for code in current_subjects
    ):
        raise HTTPException(
            status_code=400,
            detail="English/Literature qualification cannot be combined with other subjects.",
        )

    record = TeacherSubjectQualification(
        teacher_id=data.teacher_id,
        subject_id=data.subject_id,
    )
    db.add(record)
    commit_or_raise_conflict(
        db, "Teacher qualification already exists."
    )
    db.refresh(record)

    return TeacherQualificationOut(
        id=record.id,
        teacher_id=teacher.id,
        teacher_name=teacher.full_name,
        subject_id=subject.id,
        subject_name=subject.subject_name,
        subject_code=subject.subject_code,
        created_at=record.created_at,
    )


@app.get(
    "/teachers/{teacher_id}/qualifications",
    response_model=list[TeacherQualificationOut],
)
def list_teacher_qualifications(
    teacher_id: int,
    db: Session = Depends(get_db),
):
    teacher = db.get(Teacher, teacher_id)
    if teacher is None:
        raise HTTPException(status_code=404, detail="Teacher not found.")

    rows = db.execute(
        select(TeacherSubjectQualification, Subject)
        .join(
            Subject,
            TeacherSubjectQualification.subject_id == Subject.id,
        )
        .where(
            TeacherSubjectQualification.teacher_id == teacher_id
        )
        .order_by(Subject.subject_name)
    ).all()

    return [
        TeacherQualificationOut(
            id=qualification.id,
            teacher_id=teacher.id,
            teacher_name=teacher.full_name,
            subject_id=subject.id,
            subject_name=subject.subject_name,
            subject_code=subject.subject_code,
            created_at=qualification.created_at,
        )
        for qualification, subject in rows
    ]



# SEA_PATHWAY_TRACK_API_V1

class PathwayTrackCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)


class PathwayTrackOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pathway_id: int
    code: str
    name: str
    description: str | None
    is_active: bool


@app.post(
    "/pathways/{pathway_id}/tracks",
    response_model=PathwayTrackOut,
    status_code=status.HTTP_201_CREATED,
)
def create_pathway_track(
    pathway_id: int,
    data: PathwayTrackCreate,
    db: Session = Depends(get_db),
):
    pathway = db.get(Pathway, pathway_id)
    if pathway is None:
        raise HTTPException(status_code=404, detail="Pathway not found.")

    code = data.code.strip().upper()
    name = data.name.strip()

    existing = db.scalar(
        select(PathwayTrack).where(
            PathwayTrack.pathway_id == pathway_id,
            PathwayTrack.code == code,
        )
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This track code is already registered under this pathway.",
        )

    track = PathwayTrack(
        pathway_id=pathway_id,
        code=code,
        name=name,
        description=data.description,
        is_active=True,
    )
    db.add(track)
    commit_or_raise_conflict(db, "This track is already registered.")
    db.refresh(track)
    return track


@app.get(
    "/pathways/{pathway_id}/tracks",
    response_model=list[PathwayTrackOut],
)
def list_pathway_tracks(
    pathway_id: int,
    db: Session = Depends(get_db),
):
    pathway = db.get(Pathway, pathway_id)
    if pathway is None:
        raise HTTPException(status_code=404, detail="Pathway not found.")

    return list(
        db.scalars(
            select(PathwayTrack)
            .where(PathwayTrack.pathway_id == pathway_id)
            .order_by(PathwayTrack.name)
        ).all()
    )


@app.get("/tracks/{track_id}", response_model=PathwayTrackOut)
def get_pathway_track(
    track_id: int,
    db: Session = Depends(get_db),
):
    track = db.get(PathwayTrack, track_id)
    if track is None:
        raise HTTPException(status_code=404, detail="Track not found.")
    return track



# SEA_TRACK_SUBJECT_COMBINATION_API_V1

# ---------------- TRACK SUBJECTS ----------------

class TrackSubjectCreate(BaseModel):
    subject_id: int = Field(gt=0)
    subject_type: Literal["elective"] = "elective"


class TrackSubjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    track_id: int
    subject_id: int
    subject_type: str


@app.post(
    "/tracks/{track_id}/subjects",
    response_model=TrackSubjectOut,
    status_code=status.HTTP_201_CREATED,
)
def add_track_subject(
    track_id: int,
    data: TrackSubjectCreate,
    db: Session = Depends(get_db),
):
    track = db.get(PathwayTrack, track_id)
    if track is None:
        raise HTTPException(status_code=404, detail="Track not found.")

    subject = db.get(Subject, data.subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found.")

    existing = db.scalar(
        select(TrackSubject).where(
            TrackSubject.track_id == track_id,
            TrackSubject.subject_id == data.subject_id,
        )
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This subject is already registered under this track.",
        )

    link = TrackSubject(
        track_id=track_id,
        subject_id=data.subject_id,
        subject_type=data.subject_type,
    )
    db.add(link)
    commit_or_raise_conflict(db, "This subject is already registered under this track.")
    db.refresh(link)
    return link


@app.get(
    "/tracks/{track_id}/subjects",
    response_model=list[TrackSubjectOut],
)
def list_track_subjects(
    track_id: int,
    db: Session = Depends(get_db),
):
    if db.get(PathwayTrack, track_id) is None:
        raise HTTPException(status_code=404, detail="Track not found.")

    return list(
        db.scalars(
            select(TrackSubject)
            .where(TrackSubject.track_id == track_id)
            .order_by(TrackSubject.subject_id)
        ).all()
    )


# ---------------- SUBJECT COMBINATIONS ----------------

class SubjectCombinationCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=150)
    source_type: Literal["school"] = "school"


class SubjectCombinationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    track_id: int
    code: str
    name: str
    source_type: str
    is_active: bool


@app.post(
    "/tracks/{track_id}/combinations",
    response_model=SubjectCombinationOut,
    status_code=status.HTTP_201_CREATED,
)
def create_subject_combination(
    track_id: int,
    data: SubjectCombinationCreate,
    db: Session = Depends(get_db),
):
    if db.get(PathwayTrack, track_id) is None:
        raise HTTPException(status_code=404, detail="Track not found.")

    code = data.code.strip().upper()
    name = data.name.strip()

    existing = db.scalar(
        select(SubjectCombination).where(
            SubjectCombination.track_id == track_id,
            SubjectCombination.code == code,
        )
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This combination code already exists under this track.",
        )

    combination = SubjectCombination(
        track_id=track_id,
        code=code,
        name=name,
        source_type="school",
        is_active=True,
    )
    db.add(combination)
    commit_or_raise_conflict(db, "This combination already exists.")
    db.refresh(combination)
    return combination


@app.get(
    "/tracks/{track_id}/combinations",
    response_model=list[SubjectCombinationOut],
)
def list_subject_combinations(
    track_id: int,
    db: Session = Depends(get_db),
):
    if db.get(PathwayTrack, track_id) is None:
        raise HTTPException(status_code=404, detail="Track not found.")

    return list(
        db.scalars(
            select(SubjectCombination)
            .where(SubjectCombination.track_id == track_id)
            .order_by(SubjectCombination.code)
        ).all()
    )


# ---------------- SUBJECTS INSIDE COMBINATIONS ----------------

class CombinationSubjectCreate(BaseModel):
    subject_id: int = Field(gt=0)
    subject_type: Literal["elective"] = "elective"


class CombinationSubjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    combination_id: int
    subject_id: int
    subject_type: str


@app.post(
    "/combinations/{combination_id}/subjects",
    response_model=CombinationSubjectOut,
    status_code=status.HTTP_201_CREATED,
)
def add_combination_subject(
    combination_id: int,
    data: CombinationSubjectCreate,
    db: Session = Depends(get_db),
):
    combination = db.get(SubjectCombination, combination_id)
    if combination is None:
        raise HTTPException(status_code=404, detail="Combination not found.")

    subject = db.get(Subject, data.subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found.")

    eligible = db.scalar(
        select(TrackSubject).where(
            TrackSubject.track_id == combination.track_id,
            TrackSubject.subject_id == data.subject_id,
        )
    )
    if eligible is None:
        raise HTTPException(
            status_code=422,
            detail="This subject is not registered as eligible for the combination's track.",
        )

    existing = db.scalar(
        select(CombinationSubject).where(
            CombinationSubject.combination_id == combination_id,
            CombinationSubject.subject_id == data.subject_id,
        )
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This subject is already in the combination.",
        )

    current_subjects = db.scalars(
        select(CombinationSubject).where(
            CombinationSubject.combination_id == combination_id
        )
    ).all()

    if len(current_subjects) >= 3:
        raise HTTPException(
            status_code=422,
            detail="A combination can contain exactly three electives. Remove an elective before adding another.",
        )

    link = CombinationSubject(
        combination_id=combination_id,
        subject_id=data.subject_id,
        subject_type="elective",
    )
    db.add(link)
    commit_or_raise_conflict(db, "This subject is already in the combination.")
    db.refresh(link)
    return link


@app.get(
    "/combinations/{combination_id}/subjects",
    response_model=list[CombinationSubjectOut],
)
def list_combination_subjects(
    combination_id: int,
    db: Session = Depends(get_db),
):
    if db.get(SubjectCombination, combination_id) is None:
        raise HTTPException(status_code=404, detail="Combination not found.")

    return list(
        db.scalars(
            select(CombinationSubject)
            .where(CombinationSubject.combination_id == combination_id)
            .order_by(CombinationSubject.subject_id)
        ).all()
    )


@app.get("/combinations/{combination_id}/validate")
def validate_subject_combination(
    combination_id: int,
    db: Session = Depends(get_db),
):
    combination = db.get(SubjectCombination, combination_id)
    if combination is None:
        raise HTTPException(status_code=404, detail="Combination not found.")

    subjects = db.scalars(
        select(CombinationSubject).where(
            CombinationSubject.combination_id == combination_id
        )
    ).all()

    count = len(subjects)

    return {
        "combination_id": combination_id,
        "track_id": combination.track_id,
        "elective_count": count,
        "required_electives": 3,
        "is_complete": count == 3,
        "status": "complete" if count == 3 else "incomplete",
    }


# ============================================================

from class_curriculum import router as class_curriculum_router
app.include_router(class_curriculum_router)

from academic_intelligence import router as academic_intelligence_router
app.include_router(academic_intelligence_router)


from timetable_engine import router as timetable_router
app.include_router(timetable_router)


# ============================================================
# SMART EDUCATION ARENA — SECURE TEACHER DASHBOARD API
# Additive endpoints: existing records and routes are preserved.
# ============================================================

def _get_linked_teacher(current_user, db):
    """Resolve the teacher only from the authenticated user session."""
    if str(current_user.role).lower() != "teacher":
        raise HTTPException(
            status_code=403,
            detail="This area is reserved for teacher accounts."
        )

    if not current_user.teacher_id:
        raise HTTPException(
            status_code=403,
            detail="This account is not linked to a teacher profile."
        )

    teacher = db.query(Teacher).filter(
        Teacher.id == current_user.teacher_id
    ).first()

    if not teacher:
        raise HTTPException(
            status_code=404,
            detail="Linked teacher profile was not found."
        )

    return teacher


@app.get("/teacher/me")
def teacher_dashboard_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)

    return {
        "id": teacher.id,
        "full_name": teacher.full_name,
        "employee_code": teacher.employee_code,
        "email": teacher.email,
    }


@app.get("/teacher/me/assignments")
def teacher_dashboard_assignments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)

    rows = (
        db.query(TeacherAssignment, SchoolClass, Subject)
        .join(SchoolClass, TeacherAssignment.class_id == SchoolClass.id)
        .join(Subject, TeacherAssignment.subject_id == Subject.id)
        .filter(TeacherAssignment.teacher_id == teacher.id)
        .order_by(SchoolClass.class_name, Subject.subject_name)
        .all()
    )

    return [
        {
            "id": assignment.id,
            "teacher_id": teacher.id,
            "class_id": school_class.id,
            "class_name": school_class.class_name,
            "subject_id": subject.id,
            "subject_name": subject.subject_name,
        }
        for assignment, school_class, subject in rows
    ]


@app.get("/teacher/me/students")
def teacher_dashboard_students(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)

    class_ids = [
        row[0]
        for row in db.query(TeacherAssignment.class_id)
        .filter(TeacherAssignment.teacher_id == teacher.id)
        .distinct()
        .all()
    ]

    if not class_ids:
        return []

    students = (
        db.query(Student)
        .filter(Student.class_id.in_(class_ids))
        .order_by(Student.full_name)
        .all()
    )

    return [
        {
            "id": student.id,
            "admission_number": student.admission_number,
            "full_name": student.full_name,
            "class_id": student.class_id,
            "photo_path": student.photo_path,
        }
        for student in students
    ]


@app.get("/teacher/me/attendance")
def teacher_dashboard_attendance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)

    events = (
        db.query(AttendanceEvent)
        .filter(AttendanceEvent.teacher_id == teacher.id)
        .order_by(AttendanceEvent.occurred_at.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "id": event.id,
            "event_type": event.event_type,
            "classroom": event.classroom,
            "occurred_at": event.occurred_at,
            "received_at": event.received_at,
        }
        for event in events
    ]


@app.get("/teacher/me/timetable")
def teacher_dashboard_timetable(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)

    # Import at request time to avoid a circular import with timetable_engine.
    from timetable_engine import TimetableSchedule, _schedule_payload

    record = (
        db.query(TimetableSchedule)
        .filter(TimetableSchedule.status == "PUBLISHED")
        .order_by(TimetableSchedule.created_at.desc())
        .first()
    )

    if not record:
        return {
            "published": False,
            "message": "No approved timetable has been published yet.",
            "entries": [],
        }

    payload = _schedule_payload(db, record)
    entries = [
        item for item in payload.get("entries", [])
        if int(item.get("teacher_id", -1)) == int(teacher.id)
    ]

    return {
        "published": True,
        "id": record.id,
        "status": record.status,
        "academic_year": record.academic_year,
        "title": payload.get("title"),
        "days": payload.get("days", []),
        "periods": payload.get("periods", []),
        "entries": entries,
    }



# Teacher lesson plans: authenticated and scoped to the linked teacher.
@app.get("/teacher/me/lesson-plans")
def list_my_lesson_plans(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    rows = (
        db.query(TeacherLessonPlan, SchoolClass, Subject)
        .join(SchoolClass, TeacherLessonPlan.class_id == SchoolClass.id)
        .join(Subject, TeacherLessonPlan.subject_id == Subject.id)
        .filter(TeacherLessonPlan.teacher_id == teacher.id)
        .order_by(TeacherLessonPlan.plan_date.desc(), TeacherLessonPlan.created_at.desc())
        .all()
    )
    return [{
        "id": plan.id, "title": plan.title, "plan_date": plan.plan_date,
        "class_id": school_class.id, "class_name": school_class.class_name,
        "subject_id": subject.id, "subject_name": subject.subject_name,
        "objectives": plan.objectives, "activities": plan.activities,
        "resources": plan.resources, "created_at": plan.created_at,
    } for plan, school_class, subject in rows]


@app.post("/teacher/me/lesson-plans", status_code=status.HTTP_201_CREATED)
def create_my_lesson_plan(
    payload: dict = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    try:
        class_id, subject_id = int(payload.get("class_id")), int(payload.get("subject_id"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="Choose a valid assigned class and subject.")

    title = str(payload.get("title") or "").strip()
    plan_date = str(payload.get("plan_date") or "").strip()
    objectives = str(payload.get("objectives") or "").strip()
    activities = str(payload.get("activities") or "").strip()
    resources = str(payload.get("resources") or "").strip()
    if not title or not plan_date or not objectives or not activities:
        raise HTTPException(status_code=422, detail="Title, date, objectives and activities are required.")
    if len(title) > 180 or any(len(v) > 5000 for v in (objectives, activities, resources)):
        raise HTTPException(status_code=422, detail="One or more fields exceed the allowed length.")
    try:
        date.fromisoformat(plan_date)
    except ValueError:
        raise HTTPException(status_code=422, detail="Date must use YYYY-MM-DD format.")

    assignment = db.query(TeacherAssignment).filter(
        TeacherAssignment.teacher_id == teacher.id,
        TeacherAssignment.class_id == class_id,
        TeacherAssignment.subject_id == subject_id,
    ).first()
    if assignment is None:
        raise HTTPException(status_code=403, detail="You may only create plans for your assigned class and subject.")
    school_class, subject = db.get(SchoolClass, class_id), db.get(Subject, subject_id)
    if school_class is None or subject is None:
        raise HTTPException(status_code=404, detail="Selected class or subject no longer exists.")

    plan = TeacherLessonPlan(
        teacher_id=teacher.id, class_id=class_id, subject_id=subject_id,
        title=title, plan_date=plan_date, objectives=objectives,
        activities=activities, resources=resources,
    )
    db.add(plan)
    commit_or_raise_conflict(db, "The lesson plan could not be saved.")
    db.refresh(plan)
    return {
        "id": plan.id, "title": plan.title, "plan_date": plan.plan_date,
        "class_id": school_class.id, "class_name": school_class.class_name,
        "subject_id": subject.id, "subject_name": subject.subject_name,
        "objectives": plan.objectives, "activities": plan.activities,
        "resources": plan.resources, "created_at": plan.created_at,
    }


# SEA_STUDENT_DASHBOARD_API
@app.get("/student/me/dashboard")
def student_dashboard_data(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student" or not current_user.student_id:
        raise HTTPException(status_code=403, detail="Student access required.")
    student=db.get(Student,current_user.student_id)
    if not student: raise HTTPException(status_code=404, detail="Student record not found.")
    school_class=db.get(SchoolClass,student.class_id) if student.class_id else None
    subjects=[]
    if student.class_id:
        rows=(db.query(Subject).join(TeacherAssignment,TeacherAssignment.subject_id==Subject.id)
            .filter(TeacherAssignment.class_id==student.class_id).distinct().order_by(Subject.subject_name).all())
        subjects=[{"id":s.id,"subject_name":s.subject_name,"subject_code":s.subject_code,"average":None} for s in rows]
    examinations=[]
    if student.class_id:
        rows=(db.query(Examination).join(ExaminationClassLink,ExaminationClassLink.examination_id==Examination.id)
            .filter(ExaminationClassLink.class_id==student.class_id,
                Examination.status.in_(["published","PUBLISHED","approved","APPROVED"]))
            .order_by(Examination.start_date).all())
        examinations=[{"id":e.id,"exam_name":e.exam_name,"exam_type":e.exam_type,"academic_year":e.academic_year,
            "term":e.term,"start_date":e.start_date.isoformat(),"end_date":e.end_date.isoformat(),"status":e.status} for e in rows]
    timetable={"published":False,"academic_year":None,"entries":[]}
    try:
        from timetable_engine import TimetableSchedule, _schedule_payload
        record=(db.query(TimetableSchedule).filter(TimetableSchedule.status=="PUBLISHED")
            .order_by(TimetableSchedule.created_at.desc()).first())
        if record:
            payload=_schedule_payload(db,record)
            entries=payload.get("entries",[])
            entries=[x for x in entries if student.class_id is not None and
                str(x.get("class_id",x.get("school_class_id","")))==str(student.class_id)]
            timetable={"published":True,"academic_year":record.academic_year,"entries":entries}
    except Exception:
        pass
    return {"student":{"id":student.id,"full_name":student.full_name,"admission_number":student.admission_number,
        "class_id":student.class_id,"class_name":school_class.class_name if school_class else None,
        "academic_year":school_class.academic_year if school_class else None,"photo_path":student.photo_path},
        "subjects":subjects,"examinations":examinations,"timetable":timetable,
        "attendance":{"percentage":None,"message":"Student-specific attendance records are not yet available."}}

# ------------------------------------------------------------
# Teacher operations: attendance, assessments/marks, homework.
# All writes are authenticated and restricted to teacher allocations.
# ------------------------------------------------------------
def _teacher_has_assignment(db, teacher_id: int, class_id: int, subject_id: int | None = None) -> bool:
    q = db.query(TeacherAssignment).filter(
        TeacherAssignment.teacher_id == teacher_id,
        TeacherAssignment.class_id == class_id,
    )
    if subject_id is not None:
        q = q.filter(TeacherAssignment.subject_id == subject_id)
    return q.first() is not None


def _teacher_class_students(db, teacher_id: int, class_id: int):
    if not _teacher_has_assignment(db, teacher_id, class_id):
        raise HTTPException(status_code=403, detail="You are not assigned to this class.")
    return db.query(Student).filter(Student.class_id == class_id).order_by(Student.full_name).all()


@app.get("/teacher/me/operations/attendance")
def teacher_list_attendance(
    class_id: int | None = None,
    attendance_date: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    q = db.query(TeacherAttendanceRecord).filter(TeacherAttendanceRecord.teacher_id == teacher.id)
    if class_id is not None:
        if not _teacher_has_assignment(db, teacher.id, class_id):
            raise HTTPException(status_code=403, detail="You are not assigned to this class.")
        q = q.filter(TeacherAttendanceRecord.class_id == class_id)
    if attendance_date:
        try: date.fromisoformat(attendance_date)
        except ValueError: raise HTTPException(status_code=422, detail="Date must use YYYY-MM-DD.")
        q = q.filter(TeacherAttendanceRecord.attendance_date == attendance_date)
    rows = q.order_by(TeacherAttendanceRecord.attendance_date.desc(), TeacherAttendanceRecord.id.desc()).limit(500).all()
    return [{
        "id": r.id, "class_id": r.class_id, "student_id": r.student_id,
        "attendance_date": r.attendance_date, "status": r.status, "remarks": r.remarks,
        "student_name": db.get(Student, r.student_id).full_name if db.get(Student, r.student_id) else "Student",
    } for r in rows]


@app.post("/teacher/me/operations/attendance", status_code=status.HTTP_201_CREATED)
def teacher_save_attendance(
    payload: dict = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    try: class_id = int(payload.get("class_id"))
    except (TypeError, ValueError): raise HTTPException(status_code=422, detail="Choose a valid class.")
    attendance_date = str(payload.get("attendance_date") or "").strip()
    try: date.fromisoformat(attendance_date)
    except ValueError: raise HTTPException(status_code=422, detail="Date must use YYYY-MM-DD.")
    students = _teacher_class_students(db, teacher.id, class_id)
    allowed = {s.id for s in students}
    records = payload.get("records")
    if not isinstance(records, list) or not records:
        raise HTTPException(status_code=422, detail="Add at least one attendance record.")
    saved = 0
    for item in records:
        try: student_id = int(item.get("student_id"))
        except (AttributeError, TypeError, ValueError): raise HTTPException(status_code=422, detail="Invalid student record.")
        status_value = str(item.get("status") or "").lower()
        if student_id not in allowed: raise HTTPException(status_code=403, detail="A student is outside your assigned class.")
        if status_value not in {"present", "absent", "late", "excused"}:
            raise HTTPException(status_code=422, detail="Attendance must be present, absent, late or excused.")
        row = db.query(TeacherAttendanceRecord).filter_by(
            teacher_id=teacher.id, student_id=student_id, attendance_date=attendance_date
        ).first()
        if row is None:
            row = TeacherAttendanceRecord(teacher_id=teacher.id, class_id=class_id,
                student_id=student_id, attendance_date=attendance_date, status=status_value)
            db.add(row)
        row.class_id, row.status = class_id, status_value
        row.remarks = str(item.get("remarks") or "").strip()[:500]
        saved += 1
    commit_or_raise_conflict(db, "Attendance could not be saved. Refresh and try again.")
    return {"saved": saved, "attendance_date": attendance_date, "class_id": class_id}


@app.get("/teacher/me/operations/assessments")
def teacher_list_assessments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    rows = db.query(TeacherAssessmentRecord).filter(
        TeacherAssessmentRecord.teacher_id == teacher.id
    ).order_by(TeacherAssessmentRecord.assessment_date.desc(), TeacherAssessmentRecord.id.desc()).all()
    output = []
    for r in rows:
        cls, subj = db.get(SchoolClass, r.class_id), db.get(Subject, r.subject_id)
        count = db.query(TeacherAssessmentMark).filter(TeacherAssessmentMark.assessment_id == r.id).count()
        output.append({"id": r.id, "title": r.title, "class_id": r.class_id,
            "class_name": cls.class_name if cls else "Class", "subject_id": r.subject_id,
            "subject_name": subj.subject_name if subj else "Subject",
            "assessment_date": r.assessment_date, "max_marks": r.max_marks, "marked_count": count})
    return output


@app.post("/teacher/me/operations/assessments", status_code=status.HTTP_201_CREATED)
def teacher_create_assessment(
    payload: dict = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    try: class_id, subject_id = int(payload.get("class_id")), int(payload.get("subject_id"))
    except (TypeError, ValueError): raise HTTPException(status_code=422, detail="Choose an assigned class and subject.")
    title, assessment_date = str(payload.get("title") or "").strip(), str(payload.get("assessment_date") or "").strip()
    try: max_marks = float(payload.get("max_marks"))
    except (TypeError, ValueError): raise HTTPException(status_code=422, detail="Maximum marks must be a number.")
    try: date.fromisoformat(assessment_date)
    except ValueError: raise HTTPException(status_code=422, detail="Date must use YYYY-MM-DD.")
    if not title or len(title) > 180 or max_marks <= 0 or max_marks > 100000:
        raise HTTPException(status_code=422, detail="Enter a title and a valid maximum mark greater than zero.")
    if not _teacher_has_assignment(db, teacher.id, class_id, subject_id):
        raise HTTPException(status_code=403, detail="You may only assess your assigned class and subject.")
    record = TeacherAssessmentRecord(teacher_id=teacher.id, class_id=class_id,
        subject_id=subject_id, title=title, assessment_date=assessment_date, max_marks=max_marks)
    db.add(record)
    commit_or_raise_conflict(db, "Assessment could not be created.")
    db.refresh(record)
    return {"id": record.id, "title": record.title, "class_id": class_id,
        "subject_id": subject_id, "assessment_date": assessment_date, "max_marks": max_marks, "marked_count": 0}


@app.get("/teacher/me/operations/assessments/{assessment_id}/marks")
def teacher_get_assessment_marks(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    assessment = db.query(TeacherAssessmentRecord).filter_by(id=assessment_id, teacher_id=teacher.id).first()
    if not assessment: raise HTTPException(status_code=404, detail="Assessment not found.")
    students = _teacher_class_students(db, teacher.id, assessment.class_id)
    marks = {m.student_id: m for m in db.query(TeacherAssessmentMark).filter_by(assessment_id=assessment.id).all()}
    return [{"student_id": s.id, "student_name": s.full_name,
        "admission_number": s.admission_number,
        "marks": marks[s.id].marks if s.id in marks else None,
        "remarks": marks[s.id].remarks if s.id in marks else ""} for s in students]


@app.post("/teacher/me/operations/assessments/{assessment_id}/marks")
def teacher_save_assessment_marks(
    assessment_id: int,
    payload: dict = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    assessment = db.query(TeacherAssessmentRecord).filter_by(id=assessment_id, teacher_id=teacher.id).first()
    if not assessment: raise HTTPException(status_code=404, detail="Assessment not found.")
    students = {s.id for s in _teacher_class_students(db, teacher.id, assessment.class_id)}
    records = payload.get("records")
    if not isinstance(records, list): raise HTTPException(status_code=422, detail="Marks must be a list.")
    saved = 0
    for item in records:
        try: student_id, mark = int(item.get("student_id")), float(item.get("marks"))
        except (AttributeError, TypeError, ValueError): raise HTTPException(status_code=422, detail="Enter valid marks for each learner.")
        if student_id not in students: raise HTTPException(status_code=403, detail="A student is outside this assigned class.")
        if mark < 0 or mark > assessment.max_marks: raise HTTPException(status_code=422, detail=f"Marks must be between 0 and {assessment.max_marks:g}.")
        row = db.query(TeacherAssessmentMark).filter_by(assessment_id=assessment.id, student_id=student_id).first()
        if row is None:
            row = TeacherAssessmentMark(assessment_id=assessment.id, teacher_id=teacher.id, student_id=student_id, marks=mark)
            db.add(row)
        row.marks, row.remarks = mark, str(item.get("remarks") or "").strip()[:500]
        row.updated_at = utc_now()
        saved += 1
    commit_or_raise_conflict(db, "Marks could not be saved.")
    return {"saved": saved, "assessment_id": assessment.id}


@app.get("/teacher/me/operations/homework")
def teacher_list_homework(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    rows = db.query(TeacherHomeworkRecord).filter_by(teacher_id=teacher.id).order_by(
        TeacherHomeworkRecord.due_date.desc(), TeacherHomeworkRecord.id.desc()).all()
    return [{"id": r.id, "title": r.title, "class_id": r.class_id,
        "class_name": db.get(SchoolClass, r.class_id).class_name if db.get(SchoolClass, r.class_id) else "Class",
        "subject_id": r.subject_id,
        "subject_name": db.get(Subject, r.subject_id).subject_name if db.get(Subject, r.subject_id) else "Subject",
        "instructions": r.instructions, "due_date": r.due_date, "created_at": r.created_at} for r in rows]


@app.post("/teacher/me/operations/homework", status_code=status.HTTP_201_CREATED)
def teacher_create_homework(
    payload: dict = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    teacher = _get_linked_teacher(current_user, db)
    try: class_id, subject_id = int(payload.get("class_id")), int(payload.get("subject_id"))
    except (TypeError, ValueError): raise HTTPException(status_code=422, detail="Choose an assigned class and subject.")
    title, instructions, due_date = (str(payload.get(k) or "").strip() for k in ("title", "instructions", "due_date"))
    try: date.fromisoformat(due_date)
    except ValueError: raise HTTPException(status_code=422, detail="Due date must use YYYY-MM-DD.")
    if not title or not instructions or len(title) > 180 or len(instructions) > 5000:
        raise HTTPException(status_code=422, detail="Enter a title and instructions within the allowed length.")
    if not _teacher_has_assignment(db, teacher.id, class_id, subject_id):
        raise HTTPException(status_code=403, detail="You may only create homework for your assigned class and subject.")
    row = TeacherHomeworkRecord(teacher_id=teacher.id, class_id=class_id,
        subject_id=subject_id, title=title, instructions=instructions, due_date=due_date)
    db.add(row)
    commit_or_raise_conflict(db, "Homework could not be saved.")
    db.refresh(row)
    cls, subj = db.get(SchoolClass, class_id), db.get(Subject, subject_id)
    return {"id": row.id, "title": row.title, "class_id": class_id,
        "class_name": cls.class_name, "subject_id": subject_id,
        "subject_name": subj.subject_name, "instructions": row.instructions, "due_date": row.due_date}
