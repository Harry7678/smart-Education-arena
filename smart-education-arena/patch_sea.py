from pathlib import Path
import re
import shutil

main_path = Path("main.py")
app_path = Path("sea-frontend/src/App.jsx")

main = main_path.read_text()
app = app_path.read_text()

# Create backups first.
shutil.copy2(main_path, "main.py.before_auto_ids.bak")
shutil.copy2(app_path, "sea-frontend/src/App.jsx.before_auto_ids.bak")

# Backend import.
if not re.search(r"^import re$", main, re.M):
    main = "import re\n" + main

# Make generated IDs optional in API requests.
main = main.replace(
    '    subject_code: str = Field(min_length=1, max_length=30)',
    '    subject_code: str | None = Field(default=None, max_length=30)'
)
main = main.replace(
    '    admission_number: str = Field(min_length=1, max_length=50)',
    '    admission_number: str | None = Field(default=None, max_length=50)'
)

# Replace subject endpoint.
subject_block = '''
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


'''

main, count = re.subn(
    r"# --------------------------------------------------\n# 9\. SUBJECTS\n# --------------------------------------------------\n.*?(?=@app\.get\(\"/subjects\")",
    subject_block,
    main,
    count=1,
    flags=re.S,
)
if count != 1:
    raise SystemExit("STOP: Could not safely locate the subject endpoint.")

# Replace student endpoint.
student_block = '''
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

    item = Student(
        admission_number=admission,
        full_name=name,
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


'''

main, count = re.subn(
    r"# --------------------------------------------------\n# 10\. STUDENTS\n# --------------------------------------------------\n.*?(?=@app\.get\(\"/students\")",
    student_block,
    main,
    count=1,
    flags=re.S,
)
if count != 1:
    raise SystemExit("STOP: Could not safely locate the student endpoint.")

# Remove manual IDs from frontend form state.
app = app.replace(
    'const [subjectForm, setSubjectForm] = useState({ subject_name: "", subject_code: "" });',
    'const [subjectForm, setSubjectForm] = useState({ subject_name: "" });'
)
app = app.replace(
    'const [studentForm, setStudentForm] = useState({ admission_number: "", full_name: "", class_id: "" });',
    'const [studentForm, setStudentForm] = useState({ full_name: "", class_id: "" });'
)

# Update frontend submit functions.
old_subject = '''    const ok = await postSchoolRecord("subjects", {
      subject_name: subjectForm.subject_name.trim(),
      subject_code: subjectForm.subject_code.trim().toUpperCase(),
    }, "Subject saved successfully.");
    if (ok) setSubjectForm({ subject_name: "", subject_code: "" });'''

new_subject = '''    const ok = await postSchoolRecord("subjects", {
      subject_name: subjectForm.subject_name.trim(),
    }, "Subject saved successfully. Its code was generated automatically.");
    if (ok) setSubjectForm({ subject_name: "" });'''

if old_subject not in app:
    raise SystemExit("STOP: Subject submit function did not match.")

app = app.replace(old_subject, new_subject)

old_student = '''    const ok = await postSchoolRecord("students", {
      admission_number: studentForm.admission_number.trim(),
      full_name: studentForm.full_name.trim(),
      class_id: Number(studentForm.class_id),
    }, "Student registered successfully.");
    if (ok) setStudentForm({ admission_number: "", full_name: "", class_id: "" });'''

new_student = '''    const ok = await postSchoolRecord("students", {
      full_name: studentForm.full_name.trim(),
      class_id: Number(studentForm.class_id),
    }, "Student registered successfully. An admission number was generated automatically.");
    if (ok) setStudentForm({ full_name: "", class_id: "" });'''

if old_student not in app:
    raise SystemExit("STOP: Student submit function did not match.")

app = app.replace(old_student, new_student)

# Remove the manual subject-code input.
app = re.sub(
    r'              <label>Subject code \*\n.*?              </label>\n',
    '',
    app,
    count=1,
    flags=re.S,
)

# Remove the manual admission-number input.
app = re.sub(
    r'              <label>Admission number \*\n.*?              </label>\n',
    '',
    app,
    count=1,
    flags=re.S,
)

app = app.replace(
    '<div><h3>Register a subject</h3><p className="muted">Subject codes are stored in uppercase.</p></div>',
    '<div><h3>Register a subject</h3><p className="muted">SEA automatically generates a unique subject code.</p></div>'
)
app = app.replace(
    '<div><h3>Register a student</h3><p className="muted">Choose an existing class from the database.</p></div>',
    '<div><h3>Register a student</h3><p className="muted">Admission numbers are generated automatically. Choose an existing class.</p></div>'
)

# Make pending account loading refresh every 15 seconds.
old_load = '''  async function loadPending() {
    setLoading(true);
    setError("");'''

new_load = '''  async function loadPending(showLoading = true) {
    if (showLoading) setLoading(true);
    setError("");'''

if old_load not in app:
    raise SystemExit("STOP: Could not find pending-account loader.")

app = app.replace(old_load, new_load, 1)

old_effect = '''    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadPending();
  }, []);'''

new_effect = '''    } finally {
      if (showLoading) setLoading(false);
    }
  }

  useEffect(() => {
    loadPending(true);

    const refreshTimer = window.setInterval(() => {
      loadPending(false);
    }, 15000);

    return () => window.clearInterval(refreshTimer);
  }, []);'''

if old_effect not in app:
    raise SystemExit("STOP: Could not safely locate pending-account refresh effect.")

app = app.replace(old_effect, new_effect, 1)

# Final checks before saving.
assert "def generate_subject_code" in main
assert "def generate_admission_number" in main
assert "subject_code: str | None" in main
assert "admission_number: str | None" in main
assert "window.setInterval" in app
assert "loadPending(false)" in app
assert 'subject_code: ""' not in app
assert 'admission_number: ""' not in app

main_path.write_text(main)
app_path.write_text(app)

print("SUCCESS: SEA patch applied.")
print("Automatic subject codes enabled.")
print("Automatic student admission numbers enabled.")
print("Pending registrations refresh every 15 seconds.")
print("Existing database records were not changed.")
print("Backup files were created.")
