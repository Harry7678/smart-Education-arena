import argparse
from collections import defaultdict
from sqlalchemy import text
from main import engine


# ==========================================================
# SEA TEACHER ALLOCATION ENGINE
# Weekly workload balancing + qualified teacher allocation
# ==========================================================

MAX_SUBJECTS_PER_TEACHER = 2
MAX_WEEKLY_PERIODS = 45

COMPULSORY_FREQUENCIES = {
    "ENG-001": 6,
    "KIS-001": 6,
    "COM-001": 2,
    "COR-001": 6,
    "ESS-001": 6,
}

ELECTIVE_FREQUENCIES = [8, 8, 9]

# English and Literature in English may be taught by the
# same specialist teacher. Such a teacher cannot teach
# unrelated subjects.
ENGLISH_LITERATURE_CODES = {"ENG-001", "LIT-001"}

parser = argparse.ArgumentParser()
parser.add_argument(
    "--commit",
    action="store_true",
    help="Save the proposed teacher assignments to the database"
)
args = parser.parse_args()


def fetch_data(db):
    teachers = db.execute(text("""
        SELECT id, full_name
        FROM teachers
        ORDER BY id
    """)).mappings().all()

    subjects = db.execute(text("""
        SELECT id, code, name
        FROM subjects
        ORDER BY code
    """)).mappings().all()

    classes = db.execute(text("""
        SELECT id, class_name
        FROM school_classes
        ORDER BY id
    """)).mappings().all()

    allocations = db.execute(text("""
        SELECT class_id, subject_id
        FROM class_subject_allocations
        ORDER BY class_id, subject_id
    """)).mappings().all()

    qualifications = db.execute(text("""
        SELECT teacher_id, subject_id
        FROM teacher_subject_qualifications
    """)).mappings().all()

    assignments = db.execute(text("""
        SELECT teacher_id, class_id, subject_id
        FROM teacher_assignments
    """)).mappings().all()

    return teachers, subjects, classes, allocations, qualifications, assignments


def main():
    with engine.connect() as db:
        (
            teachers,
            subjects,
            classes,
            allocations,
            qualifications,
            assignments
        ) = fetch_data(db)

    teacher_names = {
        t["id"]: t["full_name"]
        for t in teachers
    }

    class_names = {
        c["id"]: c["class_name"]
        for c in classes
    }

    subject_by_id = {
        s["id"]: s
        for s in subjects
    }

    subject_by_code = {
        s["code"]: s
        for s in subjects
    }

    qualification_map = defaultdict(set)

    for q in qualifications:
        subject = subject_by_id.get(q["subject_id"])
        if subject:
            qualification_map[q["teacher_id"]].add(subject["code"])

    # ------------------------------------------------------
    # Validate teacher subject limits and specialist rules
    # ------------------------------------------------------

    print("\n========== TEACHER QUALIFICATION AUDIT ==========")

    invalid_teachers = set()

    for teacher_id, name in teacher_names.items():
        codes = qualification_map[teacher_id]

        if len(codes) > MAX_SUBJECTS_PER_TEACHER:
            invalid_teachers.add(teacher_id)
            print(
                f"INVALID: {name} has {len(codes)} subjects: "
                f"{sorted(codes)}"
            )

        if codes & ENGLISH_LITERATURE_CODES:
            if not codes.issubset(ENGLISH_LITERATURE_CODES):
                invalid_teachers.add(teacher_id)
                print(
                    f"INVALID SPECIALIST MIX: {name}: "
                    f"{sorted(codes)}"
                )

    if not invalid_teachers:
        print("No qualification-limit violations found.")

    print(f"Registered teachers: {len(teachers)}")
    print(f"Registered subjects: {len(subjects)}")
    print(f"Registered classes: {len(classes)}")
    print(f"Approved teacher-subject qualifications: {len(qualifications)}")

    # ------------------------------------------------------
    # Build weekly lesson demand for every class
    # ------------------------------------------------------

    class_subjects = defaultdict(list)

    for allocation in allocations:
        class_subjects[allocation["class_id"]].append(
            allocation["subject_id"]
        )

    weekly_demand = {}
    task_list = []
    curriculum_errors = []

    for class_id, subject_ids in class_subjects.items():

        if len(subject_ids) != 7:
            curriculum_errors.append(
                f"{class_names.get(class_id, class_id)} "
                f"has {len(subject_ids)} subjects instead of 7."
            )
            continue

        elective_ids = []

        for subject_id in subject_ids:
            subject = subject_by_id.get(subject_id)

            if not subject:
                curriculum_errors.append(
                    f"Missing subject record: class {class_id}, "
                    f"subject {subject_id}"
                )
                continue

            if subject["code"] not in COMPULSORY_FREQUENCIES:
                elective_ids.append(subject_id)

        if len(elective_ids) != 3:
            curriculum_errors.append(
                f"{class_names.get(class_id, class_id)} "
                f"has {len(elective_ids)} electives instead of 3."
            )
            continue

        elective_ids.sort(
            key=lambda sid: subject_by_id[sid]["code"]
        )

        for subject_id in subject_ids:
            code = subject_by_id[subject_id]["code"]

            if code in COMPULSORY_FREQUENCIES:
                periods = COMPULSORY_FREQUENCIES[code]
            else:
                position = elective_ids.index(subject_id)
                periods = ELECTIVE_FREQUENCIES[position]

            weekly_demand[(class_id, subject_id)] = periods

            task_list.append({
                "class_id": class_id,
                "subject_id": subject_id,
                "code": code,
                "periods": periods
            })

    if curriculum_errors:
        print("\nCURRICULUM ERRORS:")
        for error in curriculum_errors:
            print(" -", error)
        print("\nCorrect the curriculum before proceeding.")
        return

    print("\n========== WEEKLY CURRICULUM AUDIT ==========")

    total_periods = sum(weekly_demand.values())

    print(f"Class-subject allocations: {len(weekly_demand)}")
    print(f"Total weekly teaching periods: {total_periods}")
    print(f"Weekly capacity per class: 45")
    print(f"Expected total capacity: {len(classes) * 45}")

    if total_periods != len(classes) * 45:
        print("WARNING: Weekly curriculum demand does not equal class capacity.")

    # ------------------------------------------------------
    # Account for existing assignments
    # ------------------------------------------------------

    assigned_teacher = defaultdict(list)
    teacher_load = defaultdict(int)
    teacher_class_count = defaultdict(int)

    for assignment in assignments:
        teacher_id = assignment["teacher_id"]
        class_id = assignment["class_id"]
        subject_id = assignment["subject_id"]
        key = (class_id, subject_id)

        if key not in weekly_demand:
            continue

        if teacher_id not in teacher_names:
            continue

        subject = subject_by_id.get(subject_id)
        if not subject:
            continue

        code = subject["code"]

        if code not in qualification_map[teacher_id]:
            print(
                f"WARNING: Existing assignment for "
                f"{teacher_names[teacher_id]} is not supported "
                f"by a recorded qualification: {code}"
            )
            continue

        assigned_teacher[key].append(teacher_id)
        teacher_load[teacher_id] += weekly_demand[key]
        teacher_class_count[teacher_id] += 1

    # ------------------------------------------------------
    # Identify curriculum pairs already assigned
    # ------------------------------------------------------

    conflicts = []

    for key, teacher_ids in assigned_teacher.items():
        if len(set(teacher_ids)) > 1:
            conflicts.append(key)

    if conflicts:
        print("\nASSIGNMENT CONFLICTS:")
        for class_id, subject_id in conflicts:
            print(
                class_names[class_id],
                subject_by_id[subject_id]["code"],
                "has multiple teachers assigned."
            )
        print("Resolve these conflicts before continuing.")
        return

    # ------------------------------------------------------
    # Allocate unassigned class-subject pairs
    # ------------------------------------------------------

    proposals = []
    unallocated = []

    # Allocate subjects with the greatest weekly demand first.
    task_list.sort(
        key=lambda item: (
            -item["periods"],
            item["class_id"],
            item["code"]
        )
    )

    for task in task_list:
        class_id = task["class_id"]
        subject_id = task["subject_id"]
        code = task["code"]
        periods = task["periods"]

        key = (class_id, subject_id)

        # Preserve existing valid assignment.
        if assigned_teacher.get(key):
            continue

        candidates = []

        for teacher_id, teacher_subject_codes in qualification_map.items():

            if teacher_id in invalid_teachers:
                continue

            if code not in teacher_subject_codes:
                continue

            if teacher_load[teacher_id] + periods > MAX_WEEKLY_PERIODS:
                continue

            candidates.append(teacher_id)

        if not candidates:
            unallocated.append(task)
            continue

        # Balanced allocation: choose the least-loaded qualified teacher.
        chosen_teacher = min(
            candidates,
            key=lambda tid: (
                teacher_load[tid],
                teacher_class_count[tid],
                tid
            )
        )

        proposals.append({
            "teacher_id": chosen_teacher,
            "class_id": class_id,
            "subject_id": subject_id,
            "code": code,
            "periods": periods
        })

        teacher_load[chosen_teacher] += periods
        teacher_class_count[chosen_teacher] += 1

    # ------------------------------------------------------
    # Display proposed allocations
    # ------------------------------------------------------

    print("\n========== PROPOSED CLASS ALLOCATIONS ==========")

    if not proposals:
        print("No new allocations could be proposed.")

    for item in proposals:
        print(
            f"{class_names[item['class_id']]:18} | "
            f"{item['code']:8} | "
            f"{teacher_names[item['teacher_id']]:25} | "
            f"{item['periods']} periods/week"
        )

    # ------------------------------------------------------
    # Teacher workload report
    # ------------------------------------------------------

    print("\n========== TEACHER WEEKLY WORKLOAD ==========")

    active_teachers = 0

    for teacher_id, name in teacher_names.items():
        load = teacher_load[teacher_id]

        if load:
            active_teachers += 1

        subjects = sorted(qualification_map[teacher_id])

        print(
            f"{name:25} | "
            f"{load:2} periods/week | "
            f"Subjects: {', '.join(subjects) if subjects else 'NONE'}"
        )

    if active_teachers:
        print(
            f"\nAverage workload among currently allocated teachers: "
            f"{sum(teacher_load.values()) / active_teachers:.2f} "
            f"periods/week"
        )

    # ------------------------------------------------------
    # Unallocated class-subject report
    # ------------------------------------------------------

    print("\n========== UNALLOCATED CLASS-SUBJECTS ==========")

    for item in unallocated:
        print(
            f"{class_names[item['class_id']]:18} | "
            f"{item['code']:8} | "
            f"{item['periods']} periods/week"
        )

    print(f"\nNew assignments proposed: {len(proposals)}")
    print(f"Unallocated class-subjects: {len(unallocated)}")

    # ------------------------------------------------------
    # Save only when explicitly requested
    # ------------------------------------------------------

    if not args.commit:
        print("\nPREVIEW ONLY: Database was not changed.")
        print("After reviewing the results, run with --commit to save.")
        return

    if invalid_teachers:
        print("\nCOMMIT BLOCKED: Fix invalid teacher qualifications first.")
        return

    if unallocated:
        print("\nCOMMIT BLOCKED: Some class-subjects have no qualified teacher.")
        print("Add approved qualifications and run the engine again.")
        return

    with engine.begin() as db:
        for item in proposals:
            db.execute(
                text("""
                    INSERT INTO teacher_assignments
                    (teacher_id, class_id, subject_id, created_at)
                    VALUES
                    (:teacher_id, :class_id, :subject_id, CURRENT_TIMESTAMP)
                """),
                {
                    "teacher_id": item["teacher_id"],
                    "class_id": item["class_id"],
                    "subject_id": item["subject_id"]
                }
            )

    print("\nSUCCESS: All proposed teacher assignments were saved.")


if __name__ == "__main__":
    main()
