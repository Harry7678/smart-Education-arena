from datetime import datetime, timezone
from typing import Generator, Literal

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import (
    Boolean,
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

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    subject_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    subject_code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    admission_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)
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


# Create missing tables without dropping or replacing existing data.
Base.metadata.create_all(bind=engine)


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
    subject_code: str = Field(min_length=1, max_length=30)


class SubjectOut(BaseModel):
    id: int
    subject_name: str
    subject_code: str
    created_at: datetime


class StudentCreate(BaseModel):
    admission_number: str = Field(min_length=1, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)
    class_id: int = Field(gt=0)


class StudentOut(BaseModel):
    id: int
    admission_number: str
    full_name: str
    class_id: int
    class_name: str
    academic_year: str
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


# --------------------------------------------------
# 4. CREATE THE SEA API
# --------------------------------------------------

app = FastAPI(
    title="Smart Education Arena API",
    description="Backend for teacher attendance, classroom monitoring, classes, subjects, students, and teacher assignments.",
    version="0.2.0",
)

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

@app.post("/subjects", response_model=SubjectOut, status_code=status.HTTP_201_CREATED)
def create_subject(data: SubjectCreate, db: Session = Depends(get_db)):
    name = data.subject_name.strip()
    code = data.subject_code.strip().upper()
    if not name or not code:
        raise HTTPException(status_code=400, detail="Subject name and code are required.")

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


# --------------------------------------------------
# 10. STUDENTS
# --------------------------------------------------

@app.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(data: StudentCreate, db: Session = Depends(get_db)):
    admission = data.admission_number.strip()
    name = data.full_name.strip()
    if not admission or len(name) < 2:
        raise HTTPException(status_code=400, detail="Admission number and student name are required.")

    existing = db.scalar(select(Student).where(Student.admission_number == admission))
    if existing:
        raise HTTPException(status_code=409, detail="That admission number already exists.")

    school_class = db.get(SchoolClass, data.class_id)
    if school_class is None:
        raise HTTPException(status_code=404, detail="Class not found. Create the class first.")

    item = Student(admission_number=admission, full_name=name, class_id=data.class_id)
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
        .join(SchoolClass, Student.class_id == SchoolClass.id)
        .order_by(Student.full_name)
    ).all()

    return [
        StudentOut(
            id=student.id,
            admission_number=student.admission_number,
            full_name=student.full_name,
            class_id=student.class_id,
            class_name=school_class.class_name,
            academic_year=school_class.academic_year,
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
