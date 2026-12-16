from collections import defaultdict
from main import (
    SessionLocal, Teacher, Subject, SchoolClass, TeacherAssignment
)
from class_curriculum import ClassSubjectAllocation

MAX_SUBJECTS = 2
TARGET = 720 / 50

# These subjects must be paired with their language counterpart.
PAIRS = {
    "ENG-001": "LIT-001",
    "LIT-001": "ENG-001",
    "KIS-001": "FAS-001",
    "FAS-001": "KIS-001",
}

db = SessionLocal()

try:
    teachers = db.query(Teacher).order_by(Teacher.id).all()
    subjects = {s.id: s for s in db.query(Subject).all()}
    classes = {c.id: c for c in db.query(SchoolClass).all()}
    allocations = db.query(ClassSubjectAllocation).all()
    existing = db.query(TeacherAssignment).all()

    if len(teachers) != 50:
        raise ValueError(f"Expected 50 teachers, found {len(teachers)}")

    # Calculate weekly subject periods.
    by_class = defaultdict(list)
    for a in allocations:
        by_class[a.class_id].append(a)

    periods = {}
    for cid, rows in by_class.items():
        electives = sorted(
            [a for a in rows if subjects[a.subject_id].subject_code not in
             {"ENG-001", "KIS-001", "COM-001", "COR-001", "ESS-001"}],
            key=lambda a: subjects[a.subject_id].subject_code
        )

        for a in rows:
            code = subjects[a.subject_id].subject_code
            if code in ("ENG-001", "KIS-001"):
                p = 6
            elif code == "COM-001":
                p = 2
            elif code in ("COR-001", "ESS-001"):
                p = 6
            else:
                index = next(i for i, e in enumerate(electives)
                             if e.subject_id == a.subject_id)
                p = 9 if index == 2 else 8
            periods[(cid, a.subject_id)] = p

    load = defaultdict(int)
    teacher_subjects = defaultdict(set)
    proposals = []
    occupied = set()
    teacher_by_id = {t.id: t for t in teachers}

    # Preserve existing assignments.
    for a in existing:
        code = subjects[a.subject_id].subject_code
        load[a.teacher_id] += periods.get((a.class_id, a.subject_id), 0)
        teacher_subjects[a.teacher_id].add(code)
        occupied.add((a.class_id, a.subject_id))

    # Existing qualifications / assignments must obey pairing.
    for tid, codes in teacher_subjects.items():
        if len(codes) > MAX_SUBJECTS:
            raise ValueError(f"Too many subjects: {teacher_by_id[tid].full_name}")
        if len(codes) == 2:
            first, second = sorted(codes)
            if PAIRS.get(first) != second:
                raise ValueError(
                    f"Existing subject pairing violation: "
                    f"{teacher_by_id[tid].full_name}: {codes}"
                )

    pending = [a for a in allocations
               if (a.class_id, a.subject_id) not in occupied]

    pending.sort(
        key=lambda a: (
            -periods[(a.class_id, a.subject_id)],
            subjects[a.subject_id].subject_code,
            a.class_id
        )
    )

    for a in pending:
        code = subjects[a.subject_id].subject_code
        p = periods[(a.class_id, a.subject_id)]

        candidates = []

        for t in teachers:
            current = teacher_subjects[t.id]

            if not current:
                candidates.append(t)
                continue

            if code in current:
                candidates.append(t)
                continue

            if len(current) >= MAX_SUBJECTS:
                continue

            # If the teacher already teaches one of the paired
            # subjects, only allow its exact counterpart.
            if len(current) == 1:
                existing_code = next(iter(current))
                if existing_code in PAIRS:
                    if PAIRS[existing_code] == code:
                        candidates.append(t)
                    continue

                # A language subject can only pair with its counterpart.
                if code in PAIRS:
                    continue

                candidates.append(t)

        if not candidates:
            raise RuntimeError(f"No teacher available for {code}")

        chosen = min(
            candidates,
            key=lambda t: (
                abs(load[t.id] + p - TARGET),
                load[t.id],
                t.id
            )
        )

        teacher_subjects[chosen.id].add(code)
        load[chosen.id] += p

        proposals.append((chosen, a, code, p))

    print("\n========== SPECIALIST-PAIRING ALLOCATION ==========")
    for t, a, code, p in proposals:
        print(
            f"{t.employee_code} | {t.full_name:24} | "
            f"{classes[a.class_id].class_name:15} | "
            f"{code:8} | {p} periods/week"
        )

    print("\n========== TEACHER WORKLOAD ==========")
    for t in teachers:
        print(
            f"{t.employee_code} | {t.full_name:24} | "
            f"{load[t.id]:2} periods | "
            f"{', '.join(sorted(teacher_subjects[t.id])) or 'NONE'}"
        )

    print("\n========== VALIDATION ==========")
    print("Teachers:", len(teachers))
    print("Class-subject allocations:", len(allocations))
    print("Existing assignments:", len(existing))
    print("New proposals:", len(proposals))
    print("Weekly periods:", sum(periods.values()))

    violations = []
    for t in teachers:
        codes = teacher_subjects[t.id]
        if len(codes) > 2:
            violations.append(f"{t.full_name}: exceeds two subjects")
        if len(codes) == 2:
            first, second = sorted(codes)
            if PAIRS.get(first) != second:
                violations.append(
                    f"{t.full_name}: incompatible pairing {codes}"
                )

    print("Pairing violations:", violations or "NONE")
    print("Unassigned teachers:",
          [t.full_name for t in teachers if load[t.id] == 0])

    print("\nPREVIEW ONLY — DATABASE NOT CHANGED.")

finally:
    db.close()
