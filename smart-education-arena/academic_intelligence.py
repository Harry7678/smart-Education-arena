from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from main import (
    get_db,
    Teacher,
    Student,
    SchoolClass,
    Subject,
    TeacherAssignment,
    TeacherSubjectQualification,
    Pathway,
    PathwayTrack,
)

from class_curriculum import (
    ClassTrackAssignment,
    ClassSubjectAllocation,
)


router = APIRouter(
    prefix="/academic-intelligence",
    tags=["Academic Intelligence"],
)


# ---------------------------------------------------------
# SHARED READ-ONLY DATA HELPERS
# ---------------------------------------------------------

def load_school_data(db: Session):
    teachers = db.scalars(select(Teacher)).all()
    students = db.scalars(select(Student)).all()
    classes = db.scalars(
        select(SchoolClass).order_by(SchoolClass.class_name)
    ).all()
    subjects = db.scalars(select(Subject)).all()
    pathways = db.scalars(select(Pathway)).all()
    tracks = db.scalars(select(PathwayTrack)).all()
    track_assignments = db.scalars(
        select(ClassTrackAssignment)
    ).all()
    allocations = db.scalars(
        select(ClassSubjectAllocation)
    ).all()
    teacher_assignments = db.scalars(
        select(TeacherAssignment)
    ).all()
    qualifications = db.scalars(
        select(TeacherSubjectQualification)
    ).all()

    return {
        "teachers": teachers,
        "students": students,
        "classes": classes,
        "subjects": subjects,
        "pathways": pathways,
        "tracks": tracks,
        "track_assignments": track_assignments,
        "allocations": allocations,
        "teacher_assignments": teacher_assignments,
        "qualifications": qualifications,
    }


def build_indexes(data):
    return {
        "subjects_by_id": {
            item.id: item for item in data["subjects"]
        },
        "teachers_by_id": {
            item.id: item for item in data["teachers"]
        },
        "pathways_by_id": {
            item.id: item for item in data["pathways"]
        },
        "tracks_by_id": {
            item.id: item for item in data["tracks"]
        },
        "track_by_class": {
            item.class_id: item.track_id
            for item in data["track_assignments"]
        },
        "allocations_by_class": _group(
            data["allocations"], "class_id"
        ),
        "students_by_class": _group(
            [
                student for student in data["students"]
                if student.class_id is not None
            ],
            "class_id",
        ),
        "assignments_by_teacher": _group(
            data["teacher_assignments"], "teacher_id"
        ),
        "qualifications_by_teacher": _group(
            data["qualifications"], "teacher_id"
        ),
        "assignments_by_class_subject": {
            (item.class_id, item.subject_id): item
            for item in data["teacher_assignments"]
        },
        "qualified_pairs": {
            (item.teacher_id, item.subject_id)
            for item in data["qualifications"]
        },
    }


def _group(records, attribute):
    grouped = defaultdict(list)
    for record in records:
        grouped[getattr(record, attribute)].append(record)
    return grouped


def class_curriculum_record(school_class, indexes):
    track_id = indexes["track_by_class"].get(school_class.id)
    track = indexes["tracks_by_id"].get(track_id)
    pathway = (
        indexes["pathways_by_id"].get(track.pathway_id)
        if track else None
    )

    allocations = indexes["allocations_by_class"].get(
        school_class.id, []
    )

    subjects = []
    for allocation in allocations:
        subject = indexes["subjects_by_id"].get(
            allocation.subject_id
        )
        if subject:
            subjects.append({
                "subject_id": subject.id,
                "code": subject.subject_code,
                "name": subject.subject_name,
                "type": allocation.subject_type,
            })

    compulsory_count = sum(
        item["type"].lower() == "compulsory"
        for item in subjects
    )
    elective_count = sum(
        item["type"].lower() == "elective"
        for item in subjects
    )

    return {
        "class_id": school_class.id,
        "class_name": school_class.class_name,
        "academic_year": school_class.academic_year,
        "pathway": pathway.name if pathway else None,
        "pathway_code": pathway.code if pathway else None,
        "track": track.name if track else None,
        "track_id": track.id if track else None,
        "student_count": len(
            indexes["students_by_class"].get(school_class.id, [])
        ),
        "subjects": subjects,
        "total_subjects": len(subjects),
        "compulsory_count": compulsory_count,
        "elective_count": elective_count,
        "complete": (
            len(subjects) == 7
            and compulsory_count == 4
            and elective_count == 3
        ),
    }


# ---------------------------------------------------------
# 1. SCHOOL OVERVIEW
# ---------------------------------------------------------

@router.get("/overview")
def academic_overview(db: Session = Depends(get_db)):
    data = load_school_data(db)
    indexes = build_indexes(data)

    curriculum = [
        class_curriculum_record(item, indexes)
        for item in data["classes"]
    ]

    complete_classes = sum(
        item["complete"] for item in curriculum
    )

    classes_with_tracks = sum(
        item.id in indexes["track_by_class"]
        for item in data["classes"]
    )

    students_assigned = sum(
        student.class_id is not None
        for student in data["students"]
    )

    return {
        "school": "Smart Education Arena",
        "overview": {
            "teachers": len(data["teachers"]),
            "students": len(data["students"]),
            "classes": len(data["classes"]),
            "subjects": len(data["subjects"]),
            "pathways": len(data["pathways"]),
            "tracks": len(data["tracks"]),
            "teacher_assignments": len(
                data["teacher_assignments"]
            ),
            "teacher_qualifications": len(
                data["qualifications"]
            ),
        },
        "academic_structure": {
            "classes_with_tracks": classes_with_tracks,
            "classes_without_tracks": (
                len(data["classes"]) - classes_with_tracks
            ),
            "complete_curricula": complete_classes,
            "incomplete_curricula": (
                len(data["classes"]) - complete_classes
            ),
        },
        "student_distribution": {
            "students_with_class": students_assigned,
            "students_without_class": (
                len(data["students"]) - students_assigned
            ),
        },
        "curriculum_completion_percentage": round(
            complete_classes / len(data["classes"]) * 100, 1
        ) if data["classes"] else 0,
    }


# ---------------------------------------------------------
# 2. ACADEMIC STRUCTURE
# ---------------------------------------------------------

@router.get("/structure")
def academic_structure(db: Session = Depends(get_db)):
    data = load_school_data(db)
    indexes = build_indexes(data)

    result = []

    for pathway in data["pathways"]:
        pathway_tracks = [
            track for track in data["tracks"]
            if track.pathway_id == pathway.id
        ]

        track_records = []

        for track in pathway_tracks:
            track_classes = []

            for school_class in data["classes"]:
                if indexes["track_by_class"].get(
                    school_class.id
                ) == track.id:
                    track_classes.append({
                        "class_id": school_class.id,
                        "class_name": school_class.class_name,
                        "academic_year": school_class.academic_year,
                        "student_count": len(
                            indexes["students_by_class"].get(
                                school_class.id, []
                            )
                        ),
                    })

            track_records.append({
                "track_id": track.id,
                "track_code": track.code,
                "track_name": track.name,
                "active": track.is_active,
                "class_count": len(track_classes),
                "classes": track_classes,
            })

        result.append({
            "pathway_id": pathway.id,
            "pathway_code": pathway.code,
            "pathway_name": pathway.name,
            "active": pathway.is_active,
            "track_count": len(pathway_tracks),
            "tracks": track_records,
        })

    return {
        "pathway_count": len(result),
        "class_count": len(data["classes"]),
        "pathways": result,
    }


# ---------------------------------------------------------
# 3. CURRICULUM MONITORING
# ---------------------------------------------------------

@router.get("/curriculum")
def curriculum_monitoring(db: Session = Depends(get_db)):
    data = load_school_data(db)
    indexes = build_indexes(data)

    records = [
        class_curriculum_record(school_class, indexes)
        for school_class in data["classes"]
    ]

    return {
        "required_subjects_per_class": 7,
        "required_compulsory_subjects": 4,
        "required_electives": 3,
        "total_classes": len(records),
        "complete_classes": sum(
            item["complete"] for item in records
        ),
        "incomplete_classes": sum(
            not item["complete"] for item in records
        ),
        "classes": records,
    }


# ---------------------------------------------------------
# 4. TEACHER WORKLOAD AND ASSIGNMENT MONITORING
# ---------------------------------------------------------

@router.get("/teacher-workloads")
def teacher_workloads(db: Session = Depends(get_db)):
    data = load_school_data(db)
    indexes = build_indexes(data)

    result = []

    for teacher in data["teachers"]:
        assignments = indexes["assignments_by_teacher"].get(
            teacher.id, []
        )
        qualifications = indexes[
            "qualifications_by_teacher"
        ].get(teacher.id, [])

        assigned_subject_ids = sorted({
            item.subject_id for item in assignments
        })

        assigned_subjects = []
        for subject_id in assigned_subject_ids:
            subject = indexes["subjects_by_id"].get(subject_id)
            if subject:
                assigned_subjects.append({
                    "subject_id": subject.id,
                    "code": subject.subject_code,
                    "name": subject.subject_name,
                })

        assigned_classes = []
        for assignment in assignments:
            school_class = next(
                (
                    item for item in data["classes"]
                    if item.id == assignment.class_id
                ),
                None,
            )
            subject = indexes["subjects_by_id"].get(
                assignment.subject_id
            )

            if school_class and subject:
                assigned_classes.append({
                    "class_id": school_class.id,
                    "class_name": school_class.class_name,
                    "subject_code": subject.subject_code,
                    "subject_name": subject.subject_name,
                })

        qualified_subjects = []
        for qualification in qualifications:
            subject = indexes["subjects_by_id"].get(
                qualification.subject_id
            )
            if subject:
                qualified_subjects.append({
                    "code": subject.subject_code,
                    "name": subject.subject_name,
                })

        result.append({
            "teacher_id": teacher.id,
            "employee_code": teacher.employee_code,
            "teacher_name": teacher.full_name,
            "assignment_count": len(assignments),
            "distinct_assigned_subjects": len(
                assigned_subject_ids
            ),
            "qualification_count": len(qualifications),
            "assigned_subjects": assigned_subjects,
            "qualified_subjects": qualified_subjects,
            "class_assignments": assigned_classes,
            "workload_measurement": (
                "class-subject assignments; weekly periods "
                "are not stored in the current database"
            ),
        })

    result.sort(
        key=lambda item: (
            -item["assignment_count"],
            item["teacher_name"].lower(),
        )
    )

    return {
        "teacher_count": len(result),
        "total_class_subject_assignments": len(
            data["teacher_assignments"]
        ),
        "teachers": result,
    }


# ---------------------------------------------------------
# 5. SCHOOL VALIDATION
# ---------------------------------------------------------

@router.get("/validation")
def academic_validation(db: Session = Depends(get_db)):
    data = load_school_data(db)
    indexes = build_indexes(data)

    issues = []

    def report(severity, code, message, **details):
        issues.append({
            "severity": severity,
            "code": code,
            "message": message,
            **details,
        })

    # Class and curriculum checks
    for school_class in data["classes"]:
        record = class_curriculum_record(
            school_class, indexes
        )

        if record["track"] is None:
            report(
                "error",
                "CLASS_WITHOUT_TRACK",
                "Class has no assigned pathway track.",
                class_id=school_class.id,
                class_name=school_class.class_name,
            )

        if record["total_subjects"] != 7:
            report(
                "error",
                "SUBJECT_COUNT_INVALID",
                "Class must have exactly seven subjects.",
                class_id=school_class.id,
                class_name=school_class.class_name,
                actual=record["total_subjects"],
                expected=7,
            )

        if record["compulsory_count"] != 4:
            report(
                "error",
                "COMPULSORY_COUNT_INVALID",
                "Class must have four compulsory subjects.",
                class_id=school_class.id,
                class_name=school_class.class_name,
                actual=record["compulsory_count"],
                expected=4,
            )

        if record["elective_count"] != 3:
            report(
                "error",
                "ELECTIVE_COUNT_INVALID",
                "Class must have three elective subjects.",
                class_id=school_class.id,
                class_name=school_class.class_name,
                actual=record["elective_count"],
                expected=3,
            )

        expected_compulsory = {
            "ENG-001", "KIS-001", "COM-001"
        }

        if record["pathway_code"] == "STEM":
            expected_compulsory.add("COR-001")
        elif record["pathway_code"]:
            expected_compulsory.add("ESS-001")

        actual_compulsory = {
            item["code"]
            for item in record["subjects"]
            if item["type"].lower() == "compulsory"
        }

        for missing_code in sorted(
            expected_compulsory - actual_compulsory
        ):
            report(
                "error",
                "MISSING_COMPULSORY_SUBJECT",
                "A required compulsory subject is missing.",
                class_id=school_class.id,
                class_name=school_class.class_name,
                subject_code=missing_code,
            )

        track_id = indexes["track_by_class"].get(
            school_class.id
        )
        eligible_subject_ids = {
            item.subject_id
            for item in db.scalars(
                select(TrackSubject).where(
                    TrackSubject.track_id == track_id
                )
            ).all()
        } if track_id else set()

        for item in record["subjects"]:
            if (
                item["type"].lower() == "elective"
                and item["subject_id"] not in eligible_subject_ids
            ):
                report(
                    "error",
                    "INELIGIBLE_TRACK_ELECTIVE",
                    "An allocated elective is not registered under the class track.",
                    class_id=school_class.id,
                    class_name=school_class.class_name,
                    subject_code=item["code"],
                )

    # Teacher qualification and assignment checks
    for assignment in data["teacher_assignments"]:
        teacher = indexes["teachers_by_id"].get(
            assignment.teacher_id
        )
        subject = indexes["subjects_by_id"].get(
            assignment.subject_id
        )
        school_class = next(
            (
                item for item in data["classes"]
                if item.id == assignment.class_id
            ),
            None,
        )

        if not teacher or not subject or not school_class:
            report(
                "error",
                "INVALID_TEACHER_ASSIGNMENT_REFERENCE",
                "An assignment refers to a missing teacher, subject or class.",
                assignment_id=assignment.id,
            )
            continue

        if (
            assignment.teacher_id,
            assignment.subject_id,
        ) not in indexes["qualified_pairs"]:
            report(
                "error",
                "UNQUALIFIED_TEACHER_ASSIGNMENT",
                "Teacher is assigned a subject without a matching qualification record.",
                teacher_id=teacher.id,
                teacher_name=teacher.full_name,
                class_name=school_class.class_name,
                subject_code=subject.subject_code,
            )

        if (
            assignment.class_id,
            assignment.subject_id,
        ) not in indexes["assignments_by_class_subject"]:
            report(
                "warning",
                "UNMATCHED_CLASS_SUBJECT_ASSIGNMENT",
                "Assignment does not match a class-subject allocation.",
                assignment_id=assignment.id,
            )

    # Check that allocated class subjects have a teacher
    for allocation in data["allocations"]:
        if (
            allocation.class_id,
            allocation.subject_id,
        ) not in indexes["assignments_by_class_subject"]:
            school_class = next(
                (
                    item for item in data["classes"]
                    if item.id == allocation.class_id
                ),
                None,
            )
            subject = indexes["subjects_by_id"].get(
                allocation.subject_id
            )

            report(
                "warning",
                "SUBJECT_WITHOUT_TEACHER",
                "A class subject has no teacher assignment.",
                class_id=allocation.class_id,
                class_name=(
                    school_class.class_name if school_class else None
                ),
                subject_code=(
                    subject.subject_code if subject else None
                ),
            )

    # Teacher qualification limits
    for teacher in data["teachers"]:
        qualifications = indexes[
            "qualifications_by_teacher"
        ].get(teacher.id, [])

        if len(qualifications) > 2:
            report(
                "error",
                "TEACHER_QUALIFICATION_LIMIT_EXCEEDED",
                "Teacher has more than two recorded subject qualifications.",
                teacher_id=teacher.id,
                teacher_name=teacher.full_name,
                qualification_count=len(qualifications),
            )

        codes = {
            indexes["subjects_by_id"][item.subject_id].subject_code.upper()
            for item in qualifications
            if item.subject_id in indexes["subjects_by_id"]
        }

        english_literature = {"ENG-001", "LIT-001"}

        if (
            codes.intersection(english_literature)
            and not codes.issubset(english_literature)
        ):
            report(
                "error",
                "ENGLISH_LITERATURE_PAIRING_INVALID",
                "English/Literature qualification is combined with another subject.",
                teacher_id=teacher.id,
                teacher_name=teacher.full_name,
                subject_codes=sorted(codes),
            )

    errors = sum(
        item["severity"] == "error" for item in issues
    )
    warnings = sum(
        item["severity"] == "warning" for item in issues
    )

    return {
        "status": (
            "passed" if errors == 0
            else "attention_required"
        ),
        "summary": {
            "errors": errors,
            "warnings": warnings,
            "total_issues": len(issues),
            "classes_checked": len(data["classes"]),
            "teachers_checked": len(data["teachers"]),
            "assignments_checked": len(
                data["teacher_assignments"]
            ),
        },
        "issues": issues,
    }


# TrackSubject is imported here to keep the router's
# model dependencies explicit.
from main import TrackSubject
