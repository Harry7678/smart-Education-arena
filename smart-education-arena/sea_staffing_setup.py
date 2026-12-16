import argparse
from collections import defaultdict

from main import (
    SessionLocal,
    Teacher,
    Subject,
    SchoolClass,
    TeacherSubjectQualification,
    TeacherAssignment,
)
from class_curriculum import ClassSubjectAllocation


# ==========================================================
# SMART EDUCATION ARENA
# STAFF QUALIFICATION + CLASS ALLOCATION SETUP
# ==========================================================

# Each employee code is taken from the existing teacher register.
# English and Literature in English are a locked pair.

STAFF_GROUPS = {
    ("ENG-001", "LIT-001"): [
        "SEA001", "SEA002", "SEA003", "SEA004",
        "SEA006", "SEA007", "SEA008", "SEA009",
    ],

    ("KIS-001", "FAS-001"): [
        "SEA010", "SEA011", "SEA012", "SEA013",
        "SEA014", "SEA015", "SEA016",
    ],

    ("KIS-001", "KEN-001"): ["SEA017"],

    ("COR-001", "BIO-001"): [
        "SEA005", "SEA018", "SEA019", "SEA020", "SEA021",
    ],

    ("ESS-001", "GEO-001"): [
        "SEA022", "SEA023", "SEA024",
        "SEA025", "SEA026", "SEA027",
    ],

    ("COM-001",): ["SEA028", "SEA029"],

    ("CHE-001", "PHY-001"): [
        "SEA030", "SEA031", "SEA032",
    ],

    ("GEN-001", "AGR-001"): [
        "SEA033", "SEA034", "SEA035",
    ],

    ("COM-002", "ICT-001"): ["SEA036", "SEA037"],

    ("HOM-001", "SPO-001"): [
        "SEA038", "SEA039", "SEA040", "SEA041",
    ],

    ("DRA-001", "MUS-001"): [
        "SEA042", "SEA043", "SEA044",
    ],

    ("FIN-001", "BUS-001"): ["SEA045", "SEA046"],

    ("HIS-001", "CRE-001"): [
        "SEA047", "SEA048", "SEA049",
    ],

    ("HIS-001", "IRE-001"): ["SEA050"],
}


# Weekly lesson distribution:
# 9 lessons per day, 5 days per week.
# Each lesson is 40 minutes.

COMPULSORY_PERIODS = {
    "ENG-001": 6,
    "KIS-001": 6,
    "COM-001": 2,
    "COR-001": 6,
    "ESS-001": 6,
}

TRACK_ELECTIVE_PERIODS = {
    "J": {"CHE-001": 8, "PHY-001": 9, "BIO-001": 8},
    "K": {"GEN-001": 8, "AGR-001": 8, "HOM-001": 9},
    "L": {"COM-002": 8, "ICT-001": 8, "DRA-001": 9},
    "N": {"LIT-001": 9, "FAS-001": 8, "HIS-001": 8},
    "Q": {"GEO-001": 8, "HIS-001": 9, "CRE-001": 8},
    "M": {"BUS-001": 8, "GEO-001": 8, "AGR-001": 9},
    "P": {"MUS-001": 9, "FIN-001": 8, "DRA-001": 8},
    "R": {"SPO-001": 9, "BIO-001": 8, "HOM-001": 8},
}


def weekly_periods(class_name, subject_code):
    if subject_code in COMPULSORY_PERIODS:
        return COMPULSORY_PERIODS[subject_code]

    suffix = class_name.strip().split()[-1]
    return TRACK_ELECTIVE_PERIODS.get(suffix, {}).get(subject_code, 8)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--commit",
        action="store_true",
        help="Save qualifications and teacher assignments to the database.",
    )
    args = parser.parse_args()

    db = SessionLocal()

    try:
        teachers = db.query(Teacher).all()
        subjects = db.query(Subject).all()
        classes = db.query(SchoolClass).all()
        allocations = db.query(ClassSubjectAllocation).all()

        teacher_by_code = {
            t.employee_code: t for t in teachers
        }

        subject_by_code = {
            s.subject_code: s for s in subjects
        }

        subject_by_id = {
            s.id: s for s in subjects
        }

        class_by_id = {
            c.id: c for c in classes
        }

        # --------------------------------------------------
        # 1. VALIDATE THE STAFFING PLAN
        # --------------------------------------------------

        planned_codes = {
            code
            for codes in STAFF_GROUPS.values()
            for code in codes
        }

        registered_codes = set(teacher_by_code)

        if planned_codes != registered_codes:
            raise ValueError(
                "Teacher register mismatch. "
                f"Missing from plan: {sorted(registered_codes - planned_codes)}; "
                f"Unknown codes: {sorted(planned_codes - registered_codes)}"
            )

        planned_pairs = set()

        for subject_codes, employee_codes in STAFF_GROUPS.items():
            if len(subject_codes) > 2:
                raise ValueError(
                    f"More than two subjects in group: {subject_codes}"
                )

            for code in subject_codes:
                if code not in subject_by_code:
                    raise ValueError(f"Missing subject code: {code}")

            for employee_code in employee_codes:
                teacher = teacher_by_code[employee_code]

                for subject_code in subject_codes:
                    planned_pairs.add(
                        (teacher.id, subject_by_code[subject_code].id)
                    )

        # Enforce the English/Literature pairing rule.
        for employee_code, teacher in teacher_by_code.items():
            teacher_codes = set()

            for group, employee_codes in STAFF_GROUPS.items():
                if employee_code in employee_codes:
                    teacher_codes.update(group)

            if "ENG-001" in teacher_codes or "LIT-001" in teacher_codes:
                if teacher_codes != {"ENG-001", "LIT-001"}:
                    raise ValueError(
                        f"English pairing violation for {teacher.full_name}"
                    )

            if len(teacher_codes) > 2:
                raise ValueError(
                    f"Subject limit exceeded for {teacher.full_name}"
                )

        # Do not silently erase qualifications outside this plan.
        existing_qualifications = db.query(
            TeacherSubjectQualification
        ).all()

        existing_pairs = {
            (q.teacher_id, q.subject_id)
            for q in existing_qualifications
        }

        unexpected = existing_pairs - planned_pairs

        if unexpected:
            raise ValueError(
                "Existing qualifications not included in the new plan: "
                f"{unexpected}. Review before proceeding."
            )

        # --------------------------------------------------
        # 2. CHECK CLASS CURRICULUM
        # --------------------------------------------------

        if len(teachers) != 50:
            raise ValueError(
                f"Expected 50 teachers, found {len(teachers)}"
            )

        if len(classes) != 16:
            raise ValueError(
                f"Expected 16 classes, found {len(classes)}"
            )

        if len(allocations) != 112:
            raise ValueError(
                f"Expected 112 class-subject allocations, "
                f"found {len(allocations)}"
            )

        class_subject_keys = set()
        weekly_total = 0

        for allocation in allocations:
            class_obj = class_by_id[allocation.class_id]
            subject = subject_by_id[allocation.subject_id]

            key = (allocation.class_id, allocation.subject_id)

            if key in class_subject_keys:
                raise ValueError(
                    f"Duplicate class-subject allocation: {key}"
                )

            class_subject_keys.add(key)
            weekly_total += weekly_periods(
                class_obj.class_name,
                subject.subject_code,
            )

        if weekly_total != 720:
            raise ValueError(
                f"Weekly timetable total is {weekly_total}, not 720. "
                "Review subject frequencies before saving."
            )

        # --------------------------------------------------
        # 3. REGISTER QUALIFICATIONS
        # --------------------------------------------------

        missing_pairs = planned_pairs - existing_pairs

        for teacher_id, subject_id in missing_pairs:
            db.add(
                TeacherSubjectQualification(
                    teacher_id=teacher_id,
                    subject_id=subject_id,
                )
            )

        qualified_by_subject = defaultdict(list)
        qualified_by_teacher = defaultdict(set)

        for employee_code, teacher in teacher_by_code.items():
            for group, employee_codes in STAFF_GROUPS.items():
                if employee_code not in employee_codes:
                    continue

                for subject_code in group:
                    qualified_by_subject[subject_code].append(teacher)
                    qualified_by_teacher[teacher.id].add(subject_code)

        # --------------------------------------------------
        # 4. CHECK EXISTING ASSIGNMENTS
        # --------------------------------------------------

        existing_assignments = db.query(TeacherAssignment).all()

        existing_keys = set()
        teacher_load = defaultdict(int)
        teacher_assignment_count = defaultdict(int)

        for assignment in existing_assignments:
            key = (assignment.class_id, assignment.subject_id)

            if key in existing_keys:
                raise ValueError(
                    f"Duplicate existing assignment: {key}"
                )

            if key not in class_subject_keys:
                raise ValueError(
                    f"Existing assignment is outside the current "
                    f"class curriculum: {key}"
                )

            subject = subject_by_id[assignment.subject_id]
            class_obj = class_by_id[assignment.class_id]

            if subject.subject_code not in qualified_by_teacher[
                assignment.teacher_id
            ]:
                raise ValueError(
                    f"Existing teacher assignment lacks qualification: "
                    f"{assignment.teacher_id}, {subject.subject_code}"
                )

            existing_keys.add(key)

            teacher_load[assignment.teacher_id] += weekly_periods(
                class_obj.class_name,
                subject.subject_code,
            )

            teacher_assignment_count[assignment.teacher_id] += 1

        # --------------------------------------------------
        # 5. DISTRIBUTE CLASS-SUBJECT ASSIGNMENTS
        # --------------------------------------------------

        new_assignments = []

        ordered_allocations = sorted(
            allocations,
            key=lambda a: (
                a.class_id,
                subject_by_id[a.subject_id].subject_code,
            ),
        )

        for allocation in ordered_allocations:
            key = (allocation.class_id, allocation.subject_id)

            if key in existing_keys:
                continue

            class_obj = class_by_id[allocation.class_id]
            subject = subject_by_id[allocation.subject_id]
            subject_code = subject.subject_code

            candidates = qualified_by_subject.get(subject_code, [])

            if not candidates:
                raise ValueError(
                    f"No qualified teacher available for {subject_code}"
                )

            # Select the teacher with the lightest weekly workload.
            selected = min(
                candidates,
                key=lambda t: (
                    teacher_load[t.id],
                    teacher_assignment_count[t.id],
                    t.employee_code,
                ),
            )

            periods = weekly_periods(
                class_obj.class_name,
                subject_code,
            )

            new_assignments.append(
                TeacherAssignment(
                    teacher_id=selected.id,
                    class_id=class_obj.id,
                    subject_id=subject.id,
                )
            )

            teacher_load[selected.id] += periods
            teacher_assignment_count[selected.id] += 1

        # --------------------------------------------------
        # 6. FINAL VALIDATION
        # --------------------------------------------------

        total_assigned = len(existing_keys) + len(new_assignments)

        if total_assigned != len(allocations):
            raise ValueError(
                "Not all class-subject allocations have teachers."
            )

        if sum(teacher_load.values()) != 720:
            raise ValueError(
                "Teacher workload total does not equal 720 periods."
            )

        # --------------------------------------------------
        # 7. REPORT
        # --------------------------------------------------

        print("\n========== SEA STAFFING SETUP ==========")
        print(f"Registered teachers: {len(teachers)}")
        print(f"Registered subjects: {len(subjects)}")
        print(f"Classes: {len(classes)}")
        print(f"Class-subject allocations: {len(allocations)}")
        print(f"Planned qualification records: {len(planned_pairs)}")
        print(f"New qualification records: {len(missing_pairs)}")
        print(f"Existing assignments preserved: {len(existing_keys)}")
        print(f"New teacher assignments: {len(new_assignments)}")
        print(f"Total weekly periods: {weekly_total}")

        print("\n========== TEACHER WEEKLY WORKLOAD ==========")

        for teacher in sorted(
            teachers,
            key=lambda t: t.employee_code,
        ):
            subjects_for_teacher = sorted(
                qualified_by_teacher[teacher.id]
            )

            print(
                f"{teacher.employee_code} | "
                f"{teacher.full_name:25} | "
                f"{teacher_load[teacher.id]:2} periods | "
                f"{', '.join(subjects_for_teacher)}"
            )

        print("\n========== VALIDATION ==========")
        print("Maximum two subjects per teacher: PASSED")
        print("English/Literature pairing: PASSED")
        print("Existing qualifications preserved: PASSED")
        print("All class-subject allocations covered: PASSED")
        print("Weekly workload total: 720/720")

        if args.commit:
            for assignment in new_assignments:
                db.add(assignment)

            db.commit()

            print("\nSUCCESS: QUALIFICATIONS AND ASSIGNMENTS SAVED.")
        else:
            db.rollback()
            print("\nPREVIEW ONLY: DATABASE NOT CHANGED.")
            print("Run with --commit to save the staffing setup.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
