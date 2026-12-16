from pathlib import Path
import shutil

path = Path("main.py")
source = path.read_text()

if "class Examination(Base):" in source:
    raise SystemExit("Examination models already exist. No changes made.")

backup = Path("main.py.before_examination_management")
shutil.copy2(path, backup)

def replace_once(old, new, label):
    global source
    if old not in source:
        raise SystemExit(f"Could not find insertion point: {label}. Original file remains unchanged.")
    source = source.replace(old, new, 1)

replace_once(
    "from datetime import datetime, timezone",
    "from datetime import date, datetime, timezone",
    "datetime import",
)

replace_once(
    "    Boolean,\n    DateTime,",
    "    Boolean,\n    Date,\n    DateTime,",
    "SQLAlchemy Date import",
)

models = '''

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

'''

replace_once(
    "from auth.models import User",
    models + "\nfrom auth.models import User",
    "examination models",
)

schemas = '''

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

'''

replace_once(
    "# --------------------------------------------------\n# 4. CREATE THE SEA API",
    schemas + "\n# --------------------------------------------------\n# 4. CREATE THE SEA API",
    "examination schemas",
)

replace_once(
    "from auth.routes import router as auth_router",
    "from auth.routes import get_current_user, router as auth_router",
    "authenticated user import",
)

routes = '''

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

'''

source = source.rstrip() + "\n" + routes
path.write_text(source)

print("Examination management code added successfully.")
print(f"Backup saved as: {backup}")
