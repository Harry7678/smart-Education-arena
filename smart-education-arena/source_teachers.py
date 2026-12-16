from main import SessionLocal, Teacher, Subject
from sqlalchemy import text

db = SessionLocal()

try:
    print("\n" + "=" * 90)
    print("SMART EDUCATION ARENA — TEACHER SOURCE AUDIT")
    print("=" * 90)

    teachers = db.query(Teacher).order_by(Teacher.id).all()

    print(f"\nTOTAL REGISTERED TEACHERS: {len(teachers)}")

    print("\n" + "=" * 90)
    print("1. COMPLETE TEACHER REGISTER")
    print("=" * 90)

    for t in teachers:
        print(
            f"ID: {t.id} | "
            f"CODE: {t.employee_code} | "
            f"NAME: {t.full_name} | "
            f"EMAIL: {t.email}"
        )

    print("\n" + "=" * 90)
    print("2. APPROVED SUBJECT QUALIFICATIONS")
    print("=" * 90)

    qualifications = db.execute(text("""
        SELECT
            t.id AS teacher_id,
            t.employee_code,
            t.full_name,
            s.code AS subject_code,
            s.name AS subject_name
        FROM teacher_subject_qualifications q
        JOIN teachers t ON t.id = q.teacher_id
        JOIN subjects s ON s.id = q.subject_id
        ORDER BY t.id, s.code
    """)).fetchall()

    if qualifications:
        for q in qualifications:
            print(
                f"{q.employee_code} | {q.full_name} | "
                f"{q.subject_code} | {q.subject_name}"
            )
    else:
        print("NO APPROVED SUBJECT QUALIFICATIONS FOUND.")

    print("\n" + "=" * 90)
    print("3. EXISTING CLASS ASSIGNMENTS")
    print("=" * 90)

    assignments = db.execute(text("""
        SELECT
            t.employee_code,
            t.full_name,
            c.class_name,
            s.code AS subject_code,
            s.name AS subject_name
        FROM teacher_assignments a
        JOIN teachers t ON t.id = a.teacher_id
        JOIN school_classes c ON c.id = a.class_id
        JOIN subjects s ON s.id = a.subject_id
        ORDER BY t.id, c.class_name
    """)).fetchall()

    if assignments:
        for a in assignments:
            print(
                f"{a.employee_code} | {a.full_name} | "
                f"{a.class_name} | {a.subject_code} | {a.subject_name}"
            )
    else:
        print("NO CLASS ASSIGNMENTS FOUND.")

    print("\n" + "=" * 90)
    print("4. SUBJECT REGISTER")
    print("=" * 90)

    subjects = db.query(Subject).order_by(Subject.id).all()

    for s in subjects:
        print(f"{s.id} | {s.subject_code} | {s.subject_name}")

    print("\n" + "=" * 90)
    print("5. TEACHER COUNTS")
    print("=" * 90)

    print("Registered teachers:", len(teachers))
    print("Teachers with qualifications:",
          len(set(q.teacher_id for q in qualifications)))
    print("Teachers with class assignments:",
          len(set(a.employee_code for a in assignments)))

    print("\nAUDIT COMPLETE — NO DATABASE CHANGES MADE.")

finally:
    db.close()
