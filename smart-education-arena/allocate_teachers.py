from collections import defaultdict

from main import (
    SessionLocal,
    Teacher,
    Subject,
    SchoolClass,
    TeacherAssignment,
    TeacherSubjectQualification,
)
from class_curriculum import ClassSubjectAllocation


def allocate_teachers(apply=False):
    db = SessionLocal()

    try:
        teachers = db.query(Teacher).order_by(Teacher.id).all()
        subjects = db.query(Subject).all()
        classes = db.query(SchoolClass).order_by(
            SchoolClass.id
        ).all()

        qualifications = db.query(
            TeacherSubjectQualification
        ).all()

        subject_by_id = {
            s.id: s for s in subjects
        }

        qualified_teachers = defaultdict(list)

        for q in qualifications:
            qualified_teachers[q.subject_id].append(
                q.teacher_id
            )

        existing = db.query(TeacherAssignment).all()

        assigned_pairs = {
            (a.class_id, a.subject_id)
            for a in existing
        }

        workload = defaultdict(int)

        for assignment in existing:
            workload[assignment.teacher_id] += 1

        teacher_subjects = defaultdict(set)

        for q in qualifications:
            teacher_subjects[q.teacher_id].add(q.subject_id)

        proposals = []
        missing = []

        allocations = db.query(
            ClassSubjectAllocation
        ).order_by(
            ClassSubjectAllocation.class_id,
            ClassSubjectAllocation.id
        ).all()

        for allocation in allocations:

            class_id = allocation.class_id
            subject_id = allocation.subject_id

            if (class_id, subject_id) in assigned_pairs:
                continue

            subject = subject_by_id.get(subject_id)

            if not subject:
                continue

            eligible = qualified_teachers[subject_id]

            if not eligible:
                missing.append({
                    "class_id": class_id,
                    "subject": subject.subject_code
                })
                continue

            # English and Literature specialists
            if subject.subject_code in ["ENG-001", "LIT-001"]:
                eligible = [
                    tid for tid in eligible
                    if teacher_subjects[tid] == {subject_id}
                ]

            if not eligible:
                missing.append({
                    "class_id": class_id,
                    "subject": subject.subject_code
                })
                continue

            # Choose the qualified teacher with the
            # lowest current allocation workload.
            eligible.sort(
                key=lambda tid: (workload[tid], tid)
            )

            teacher_id = eligible[0]

            proposals.append({
                "teacher_id": teacher_id,
                "class_id": class_id,
                "subject_id": subject_id,
                "teacher": db.get(Teacher, teacher_id).full_name,
                "class": db.get(SchoolClass, class_id).class_name,
                "subject": subject.subject_code
            })

            workload[teacher_id] += 1

        print("\n========== TEACHER ALLOCATION PREVIEW ==========")

        for p in proposals:
            print(
                f"{p['teacher']} | {p['class']} | "
                f"{p['subject']}"
            )

        print("\n========== UNALLOCATED SUBJECTS ==========")

        for item in missing:
            school_class = db.get(
                SchoolClass, item["class_id"]
            )
            print(
                f"{school_class.class_name} | "
                f"{item['subject']} | NO QUALIFIED TEACHER"
            )

        print("\n========== TEACHER WORKLOAD ==========")

        for teacher in teachers:
            print(
                f"{teacher.full_name}: "
                f"{workload[teacher.id]} class assignments"
            )

        print("\n========== SUMMARY ==========")
        print("Teachers:", len(teachers))
        print("Subjects:", len(subjects))
        print("Classes:", len(classes))
        print("New assignments:", len(proposals))
        print("Unallocated class-subjects:", len(missing))

        if apply:
            for p in proposals:
                db.add(
                    TeacherAssignment(
                        teacher_id=p["teacher_id"],
                        class_id=p["class_id"],
                        subject_id=p["subject_id"]
                    )
                )

            db.commit()
            print("\nASSIGNMENTS SAVED SUCCESSFULLY.")
        else:
            print("\nPREVIEW ONLY. DATABASE NOT CHANGED.")
            print("Set apply=True after reviewing the results.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    allocate_teachers(apply=False)
