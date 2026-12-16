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
