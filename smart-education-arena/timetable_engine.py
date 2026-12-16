"""
Smart Education Arena - Timetable Engine
Additive module: does not modify existing staffing, curriculum, or authentication code.

Requires:
    pip install "ortools>=9.10" "reportlab>=4.0"

Register in main.py AFTER the existing routers:
    from timetable_engine import router as timetable_router
    app.include_router(timetable_router)

Endpoints:
    POST /timetable/generate
    GET  /timetable
    GET  /timetable/{timetable_id}
    GET  /timetable/{timetable_id}/class/{class_id}/pdf
    GET  /timetable/{timetable_id}/teacher/{teacher_id}/pdf
"""

from __future__ import annotations

import io
import json
import colorsys
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape
from typing import Any

from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import Session

import main
from class_curriculum import ClassSubjectAllocation
from ortools.sat.python import cp_model

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage,
    KeepTogether,
)


router = APIRouter(prefix="/timetable", tags=["Timetable Management"])

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

# Nine 40-minute lessons per day. Breaks are not teaching periods.
PERIODS = [
    {"number": 1, "start": "08:00", "end": "08:40"},
    {"number": 2, "start": "08:40", "end": "09:20"},
    {"number": 3, "start": "09:35", "end": "10:15"},
    {"number": 4, "start": "10:15", "end": "10:55"},
    {"number": 5, "start": "11:35", "end": "12:15"},
    {"number": 6, "start": "12:15", "end": "12:55"},
    {"number": 7, "start": "14:00", "end": "14:40"},
    {"number": 8, "start": "14:40", "end": "15:20"},
    {"number": 9, "start": "15:20", "end": "16:00"},
]

BREAKS_AFTER = {
    2: ("SHORT BREAK", "09:20", "09:35"),
    4: ("LONG BREAK", "10:55", "11:35"),
    6: ("LUNCH", "12:55", "14:00"),
}

DEFAULT_FREQUENCIES = {
    "ENG-001": 6,
    "KIS-001": 6,
    "COM-001": 2,
    "COR-001": 6,
    "ESS-001": 6,
}
DEFAULT_ELECTIVE_FREQUENCIES = [8, 8, 9]


class TimetableSchedule(main.Base):
    __tablename__ = "sea_timetable_schedules"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(30), nullable=False, default="DRAFT")
    solver_status = Column(String(30), nullable=False)
    academic_year = Column(String(30), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    payload = Column(Text, nullable=False)


# Create only the new table; existing tables and records are preserved.
main.Base.metadata.create_all(bind=main.engine)


def _teacher_name(teacher: Any) -> str:
    return str(getattr(teacher, "full_name", "Unknown teacher"))


def _subject_code(subject: Any) -> str:
    return str(getattr(subject, "subject_code", getattr(subject, "code", ""))).upper()


def _subject_name(subject: Any) -> str:
    return str(getattr(subject, "subject_name", getattr(subject, "name", "")))


def _get_curriculum_rows(db: Session, class_id: int):
    return (
        db.query(ClassSubjectAllocation)
        .filter(ClassSubjectAllocation.class_id == class_id)
        .all()
    )


def _build_inputs(db: Session, options: dict[str, Any]):
    classes = db.query(main.SchoolClass).order_by(main.SchoolClass.id).all()
    teachers = db.query(main.Teacher).all()
    subjects = db.query(main.Subject).all()
    assignments = db.query(main.TeacherAssignment).all()

    if not classes:
        raise ValueError("No school classes were found.")
    if not teachers or not subjects or not assignments:
        raise ValueError("Teachers, subjects and teacher assignments must exist before timetable generation.")

    teacher_by_id = {item.id: item for item in teachers}
    subject_by_id = {item.id: item for item in subjects}
    assignment_map: dict[tuple[int, int], int] = {}

    for assignment in assignments:
        if assignment.teacher_id not in teacher_by_id:
            raise ValueError(f"Assignment {assignment.id} references a missing teacher.")
        if assignment.subject_id not in subject_by_id:
            raise ValueError(f"Assignment {assignment.id} references a missing subject.")
        key = (assignment.class_id, assignment.subject_id)
        if key in assignment_map and assignment_map[key] != assignment.teacher_id:
            raise ValueError(
                f"Class {assignment.class_id}, subject {assignment.subject_id} "
                "has multiple assigned teachers. Resolve this before scheduling."
            )
        assignment_map[key] = assignment.teacher_id

    frequencies = dict(DEFAULT_FREQUENCIES)
    custom_frequencies = options.get("subject_frequencies", {})
    if custom_frequencies:
        if not isinstance(custom_frequencies, dict):
            raise ValueError("subject_frequencies must be an object keyed by subject code.")
        frequencies.update({str(k).upper(): int(v) for k, v in custom_frequencies.items()})

    elective_frequencies = options.get(
        "elective_frequencies", DEFAULT_ELECTIVE_FREQUENCIES
    )
    elective_frequencies = [int(value) for value in elective_frequencies]
    if len(elective_frequencies) != 3:
        raise ValueError("elective_frequencies must contain exactly three numbers.")
    if any(value < 1 or value > 15 for value in elective_frequencies):
        raise ValueError("Each elective frequency must be between 1 and 15.")

    class_inputs = []
    warnings = []
    seen_class_ids = set()

    for school_class in classes:
        rows = _get_curriculum_rows(db, school_class.id)
        if not rows:
            raise ValueError(
                f"{school_class.class_name} has no saved curriculum allocations."
            )

        curriculum_subject_ids = []
        for row in rows:
            if row.subject_id not in curriculum_subject_ids:
                curriculum_subject_ids.append(row.subject_id)

        if len(curriculum_subject_ids) != 7:
            raise ValueError(
                f"{school_class.class_name} has {len(curriculum_subject_ids)} "
                "curriculum subjects; exactly 7 are required."
            )

        class_subjects = []
        for subject_id in curriculum_subject_ids:
            subject = subject_by_id.get(subject_id)
            if subject is None:
                raise ValueError(
                    f"{school_class.class_name} references missing subject ID {subject_id}."
                )
            teacher_id = assignment_map.get((school_class.id, subject_id))
            if teacher_id is None:
                raise ValueError(
                    f"No teacher assignment for {school_class.class_name} - "
                    f"{_subject_code(subject)}."
                )
            class_subjects.append({
                "subject_id": subject.id,
                "code": _subject_code(subject),
                "name": _subject_name(subject),
                "teacher_id": teacher_id,
                "teacher_name": _teacher_name(teacher_by_id[teacher_id]),
                "allocation_id": next(
                    (getattr(row, "id", 0) for row in rows if row.subject_id == subject_id),
                    0,
                ),
            })

        by_code = {item["code"]: item for item in class_subjects}
        required_core = ["ENG-001", "KIS-001", "COM-001"]
        for code in required_core:
            if code not in by_code:
                raise ValueError(f"{school_class.class_name} is missing compulsory subject {code}.")

        math_code = "COR-001" if "COR-001" in by_code else "ESS-001"
        if math_code not in by_code:
            raise ValueError(f"{school_class.class_name} is missing its mathematics subject.")

        compulsory_codes = set(required_core + [math_code])
        electives = [item for item in class_subjects if item["code"] not in compulsory_codes]
        if len(electives) != 3:
            raise ValueError(
                f"{school_class.class_name} must have exactly 3 electives; found {len(electives)}."
            )

        # Keep the curriculum's stored order where possible, with subject ID as a stable fallback.
        electives.sort(key=lambda item: (item["allocation_id"], item["subject_id"]))
        subject_frequency = {
            "ENG-001": frequencies.get("ENG-001", 6),
            "KIS-001": frequencies.get("KIS-001", 6),
            "COM-001": frequencies.get("COM-001", 2),
            math_code: frequencies.get(math_code, 6),
        }
        for index, elective in enumerate(electives):
            subject_frequency[elective["code"]] = elective_frequencies[index]

        total = sum(subject_frequency.values())
        if total != 45:
            raise ValueError(
                f"{school_class.class_name} has configured weekly frequencies totalling "
                f"{total}, not 45. Adjust subject_frequencies/elective_frequencies."
            )

        for item in class_subjects:
            item["weekly_periods"] = subject_frequency[item["code"]]

        class_inputs.append({
            "class_id": school_class.id,
            "class_name": school_class.class_name,
            "academic_year": getattr(school_class, "academic_year", None),
            "subjects": class_subjects,
        })
        seen_class_ids.add(school_class.id)

    # Reject orphan assignments rather than silently ignoring them.
    class_ids = {item["class_id"] for item in class_inputs}
    orphaned = sorted({a.class_id for a in assignments if a.class_id not in class_ids})
    if orphaned:
        raise ValueError(f"Teacher assignments reference unknown classes: {orphaned}")

    # A teacher may teach many classes, but the existing policy limits them to two distinct subjects.
    teacher_subjects: dict[int, set[str]] = {}
    for assignment in assignments:
        teacher_subjects.setdefault(assignment.teacher_id, set()).add(
            _subject_code(subject_by_id[assignment.subject_id])
        )
    over_limit = [
        f"{_teacher_name(teacher_by_id[teacher_id])}: {sorted(codes)}"
        for teacher_id, codes in teacher_subjects.items()
        if len(codes) > 2
    ]
    if over_limit:
        raise ValueError(
            "The current staffing data violates the maximum-two-subject policy: "
            + "; ".join(over_limit)
        )

    return class_inputs, teacher_by_id, warnings


def _solve(class_inputs: list[dict[str, Any]], options: dict[str, Any]):
    model = cp_model.CpModel()
    variables = {}
    teacher_slot_vars: dict[tuple[int, int, int], list] = {}
    class_subject_vars: dict[tuple[int, int], list] = {}
    class_slot_vars: dict[tuple[int, int, int], list] = {}

    # Variable: one candidate lesson for a class/subject/day/period.
    for class_data in class_inputs:
        cid = class_data["class_id"]
        for subject in class_data["subjects"]:
            sid = subject["subject_id"]
            tid = subject["teacher_id"]
            key_vars = []
            for day in range(5):
                daily_vars = []
                for period in range(9):
                    variable = model.NewBoolVar(
                        f"x_c{cid}_s{sid}_d{day}_p{period}"
                    )
                    variables[(cid, sid, day, period)] = variable
                    key_vars.append(variable)
                    daily_vars.append(variable)
                    class_slot_vars.setdefault((cid, day, period), []).append(variable)
                    teacher_slot_vars.setdefault((tid, day, period), []).append(variable)
                # Avoid scheduling the same subject more than twice on one day.
                model.Add(sum(daily_vars) <= 2)
                # Avoid back-to-back periods of the same subject for the same class.
                for period in range(8):
                    model.Add(daily_vars[period] + daily_vars[period + 1] <= 1)
            model.Add(sum(key_vars) == subject["weekly_periods"])
            class_subject_vars[(cid, sid)] = key_vars

    # Every class has exactly one lesson in every teaching period.
    for class_data in class_inputs:
        cid = class_data["class_id"]
        for day in range(5):
            for period in range(9):
                model.Add(sum(class_slot_vars[(cid, day, period)]) == 1)

    # A teacher cannot teach two different classes/subjects in the same period.
    for slot_vars in teacher_slot_vars.values():
        model.Add(sum(slot_vars) <= 1)

    # Solve as a constraint-satisfaction problem first; hard rules take priority.
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(options.get("solver_time_limit_seconds", 90))
    solver.parameters.num_search_workers = int(options.get("solver_workers", 8))
    solver.parameters.random_seed = int(options.get("random_seed", 42))
    solver.parameters.log_search_progress = False

    status = solver.Solve(model)
    status_name = solver.StatusName(status)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise ValueError(
            f"No complete timetable could be generated. Solver status: {status_name}. "
            "Review teacher allocations or adjust the configured lesson frequencies."
        )

    entries = []
    class_lookup = {item["class_id"]: item for item in class_inputs}
    for class_data in class_inputs:
        cid = class_data["class_id"]
        for subject in class_data["subjects"]:
            sid = subject["subject_id"]
            for day in range(5):
                for period in range(9):
                    if solver.Value(variables[(cid, sid, day, period)]):
                        period_data = PERIODS[period]
                        entries.append({
                            "class_id": cid,
                            "class_name": class_data["class_name"],
                            "subject_id": sid,
                            "subject_code": subject["code"],
                            "subject_name": subject["name"],
                            "teacher_id": subject["teacher_id"],
                            "teacher_name": subject["teacher_name"],
                            "day": DAYS[day],
                            "day_index": day,
                            "period": period + 1,
                            "period_index": period,
                            "start": period_data["start"],
                            "end": period_data["end"],
                        })

    return entries, status_name, solver.ObjectiveValue()


def _validate(entries: list[dict[str, Any]], class_inputs: list[dict[str, Any]]):
    errors = []
    class_slots = set()
    teacher_slots = set()
    counts: dict[tuple[int, str], int] = {}

    for entry in entries:
        class_slot = (entry["class_id"], entry["day_index"], entry["period_index"])
        teacher_slot = (entry["teacher_id"], entry["day_index"], entry["period_index"])
        if class_slot in class_slots:
            errors.append(f"Class clash: {entry['class_name']} {entry['day']} P{entry['period']}.")
        class_slots.add(class_slot)
        if teacher_slot in teacher_slots:
            errors.append(
                f"Teacher clash: {entry['teacher_name']} {entry['day']} P{entry['period']}."
            )
        teacher_slots.add(teacher_slot)
        key = (entry["class_id"], entry["subject_code"])
        counts[key] = counts.get(key, 0) + 1

    expected_slots = len(class_inputs) * 45
    if len(entries) != expected_slots:
        errors.append(f"Expected {expected_slots} lessons, generated {len(entries)}.")

    for class_data in class_inputs:
        cid = class_data["class_id"]
        for subject in class_data["subjects"]:
            actual = counts.get((cid, subject["code"]), 0)
            expected = subject["weekly_periods"]
            if actual != expected:
                errors.append(
                    f"{class_data['class_name']} {subject['code']}: "
                    f"expected {expected}, found {actual}."
                )

    return {
        "valid": not errors,
        "errors": errors,
        "total_lessons": len(entries),
        "expected_lessons": expected_slots,
        "class_clashes": sum(1 for item in errors if item.startswith("Class clash")),
        "teacher_clashes": sum(1 for item in errors if item.startswith("Teacher clash")),
    }


def _schedule_payload(db: Session, record: TimetableSchedule):
    try:
        return json.loads(record.payload)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Stored timetable data is unreadable.") from exc


def _subject_colour(code: str):
    # Stable, readable pastel colour based on the subject code.
    value = sum((index + 1) * ord(char) for index, char in enumerate(code))
    hue = (value % 360) / 360.0
    red, green, blue = colorsys.hsv_to_rgb(hue, 0.28, 0.98)
    return colors.Color(red, green, blue)


def _pdf_bytes(title: str, subtitle: str, entries: list[dict[str, Any]], kind: str):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=9 * mm,
        leftMargin=9 * mm,
        topMargin=5 * mm,
        bottomMargin=6 * mm,
        title=title,
        author="Smart Education Arena",
    )
    styles = getSampleStyleSheet()
    school_style = ParagraphStyle(
        "SchoolTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=14, leading=15, alignment=TA_CENTER, spaceAfter=1,
    )
    subtitle_style = ParagraphStyle(
        "TimetableSubtitle", parent=styles["Normal"], fontName="Helvetica-Bold",
        fontSize=9, leading=10, alignment=TA_CENTER, spaceAfter=1,
    )
    cell_style = ParagraphStyle(
        "CellText", parent=styles["Normal"], fontName="Helvetica",
        fontSize=7.5, leading=8.5, alignment=TA_CENTER,
    )
    small_style = ParagraphStyle(
        "SmallText", parent=styles["Normal"], fontName="Helvetica",
        fontSize=7, leading=8, alignment=TA_LEFT,
    )

    story = []
    badge_path = Path(__file__).resolve().parent / "sea-frontend" / "public" / "kinango-badge.png"
    header_cells = []
    if badge_path.exists():
        badge = RLImage(str(badge_path), width=27 * mm, height=27 * mm)
        badge.hAlign = "LEFT"
        header_cells = [[badge, [
            Paragraph("SCHOOL TIMETABLE", school_style),
            Paragraph(subtitle, subtitle_style),
        ], ""]]
        header = Table(header_cells, colWidths=[31 * mm, 217 * mm, 31 * mm])
        header.hAlign = "CENTER"
        header.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, 0), "CENTER"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(header)
    else:
        story.append(Paragraph("SCHOOL TIMETABLE", school_style))
        story.append(Paragraph(
            "Official school badge not found at sea-frontend/public/kinango-badge.png",
            small_style,
        ))
        story.append(Paragraph(subtitle, subtitle_style))
    story.append(Spacer(1, 1.5 * mm))

    # Each timetable is a 9-period grid with explicit break rows.
    lesson_row_periods = {}
    if kind == "class":
        lookup = {
            (item["day_index"], item["period_index"]): item
            for item in entries
        }
        heading = ["TIME"] + DAYS
        data = [heading]
        row_kinds = {}
        for period_index, period in enumerate(PERIODS):
            row = [Paragraph(f"<b>P{period['number']}</b><br/>{period['start']}-{period['end']}", cell_style)]
            for day_index in range(5):
                item = lookup.get((day_index, period_index))
                if item:
                    row.append(Paragraph(
                        f"<b><font size='10'>{escape(str(item['subject_code']))}</font></b>"
                        f"<br/><b><font size='8.5'>{escape(str(item['subject_name']))}</font></b>"
                        f"<br/><font size='7.5'>{escape(str(item['teacher_name']))}</font>",
                        cell_style
                    ))
                else:
                    row.append("—")
            data.append(row)
            lesson_row_periods[len(data) - 1] = period_index
            row_kinds[len(data) - 1] = "lesson"
            if period["number"] in BREAKS_AFTER:
                label, start, end = BREAKS_AFTER[period["number"]]
                data.append([Paragraph(f"<b>{escape(str(label))}</b><br/>{start}-{end}", cell_style), "", "", "", "", ""])
                row_kinds[len(data) - 1] = "break"

        widths = [25 * mm] + [48 * mm] * 5
    else:
        lookup = {
            (item["day_index"], item["period_index"]): item
            for item in entries
        }
        heading = ["TIME"] + DAYS
        data = [heading]
        row_kinds = {}
        for period_index, period in enumerate(PERIODS):
            row = [Paragraph(f"<b>P{period['number']}</b><br/>{period['start']}-{period['end']}", cell_style)]
            for day_index in range(5):
                item = lookup.get((day_index, period_index))
                if item:
                    row.append(Paragraph(
                        f"<b><font size='10'>{escape(str(item['subject_code']))}</font></b>"
                        f"<br/><b><font size='8.5'>{escape(str(item['class_name']))}</font></b>"
                        f"<br/><b><font size='7.5'>{escape(str(item['subject_name']))}</font></b>",
                        cell_style
                    ))
                else:
                    row.append("FREE")
            data.append(row)
            lesson_row_periods[len(data) - 1] = period_index
            row_kinds[len(data) - 1] = "lesson"
            if period["number"] in BREAKS_AFTER:
                label, start, end = BREAKS_AFTER[period["number"]]
                data.append([Paragraph(f"<b>{escape(str(label))}</b><br/>{start}-{end}", cell_style), "", "", "", "", ""])
                row_kinds[len(data) - 1] = "break"
        widths = [25 * mm] + [48 * mm] * 5

    table = Table(data, colWidths=widths, repeatRows=1)
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#183153")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#9AA7B5")),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]
    for row_index, row_kind in row_kinds.items():
        if row_kind == "break":
            commands.extend([
                ("SPAN", (0, row_index), (-1, row_index)),
                ("BACKGROUND", (0, row_index), (-1, row_index), colors.HexColor("#E8EDF2")),
                ("TEXTCOLOR", (0, row_index), (-1, row_index), colors.HexColor("#263746")),
                ("FONTNAME", (0, row_index), (-1, row_index), "Helvetica-Bold"),
                ("FONTSIZE", (0, row_index), (-1, row_index), 7),
                ("TOPPADDING", (0, row_index), (-1, row_index), 2),
                ("BOTTOMPADDING", (0, row_index), (-1, row_index), 2),
            ])
        else:
            period_index = lesson_row_periods[row_index]
            for column_index in range(1, 6):
                item = lookup.get((column_index - 1, period_index))
                if item:
                    commands.append((
                        "BACKGROUND",
                        (column_index, row_index),
                        (column_index, row_index),
                        _subject_colour(item["subject_code"])
                    ))

    table.setStyle(TableStyle(commands))
    story.append(table)
    story.append(Spacer(1, 2 * mm))

    # Subject key.
    subject_map = {}
    for item in entries:
        subject_map[item["subject_code"]] = item["subject_name"]
    key_text = "SUBJECT KEY: " + "   |   ".join(
        f"<b>{escape(str(code))}</b> - {escape(str(name))}" for code, name in sorted(subject_map.items())
    )
    story.append(Paragraph(key_text, small_style))
    story.append(Spacer(1, 3 * mm))

    approvals = Table(
        [[
            "PREPARED BY: __________________________",
            "APPROVED BY: __________________________",
            "HEAD OF CURRICULUM IMPLEMENTATION: __________________________",
            "SCHOOL STAMP: __________________",
        ]],
        colWidths=[62 * mm, 62 * mm, 100 * mm, 55 * mm],
        rowHeights=[9 * mm],
    )
    approvals.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("FONTSIZE", (0, 0), (-1, -1), 6.5),
        ("LINEABOVE", (0, 0), (-1, -1), 0.5, colors.HexColor("#596579")),
    ]))
    story.append(approvals)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def _pdf_response(pdf: bytes, filename: str):
    return StreamingResponse(
        io.BytesIO(pdf),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/generate")
def generate_timetable(
    options: dict[str, Any] = Body(default={}),
    db: Session = Depends(main.get_db),
    current_user=Depends(main.get_current_user),
):
    """
    Generate and save a validated DRAFT timetable.
    Defaults are configurable; this endpoint does not publish the schedule.
    """
    _require_timetable_review_access(current_user)

    try:
        class_inputs, teacher_by_id, warnings = _build_inputs(db, options)
        entries, solver_status, objective = _solve(class_inputs, options)
        validation = _validate(entries, class_inputs)
        if not validation["valid"]:
            raise ValueError(
                "Generated timetable failed independent validation: "
                + " | ".join(validation["errors"][:12])
            )

        academic_years = sorted({
            str(item["academic_year"])
            for item in class_inputs if item["academic_year"] is not None
        })
        payload = {
            "title": "SEA Weekly Timetable",
            "created_at": datetime.utcnow().isoformat() + "Z",
            "status": "DRAFT",
            "solver_status": solver_status,
            "objective_value": objective,
            "days": DAYS,
            "periods": PERIODS,
            "breaks_after": {
                str(key): {"name": value[0], "start": value[1], "end": value[2]}
                for key, value in BREAKS_AFTER.items()
            },
            "classes": class_inputs,
            "entries": entries,
            "validation": validation,
            "warnings": warnings,
            "configuration": {
                "subject_frequencies": options.get("subject_frequencies", DEFAULT_FREQUENCIES),
                "elective_frequencies": options.get(
                    "elective_frequencies", DEFAULT_ELECTIVE_FREQUENCIES
                ),
                "solver_time_limit_seconds": options.get("solver_time_limit_seconds", 90),
            },
        }
        record = TimetableSchedule(
            status="DRAFT",
            solver_status=solver_status,
            academic_year=", ".join(academic_years) if academic_years else None,
            payload=json.dumps(payload, ensure_ascii=False),
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        return {
            "message": "A complete timetable draft was generated and saved.",
            "timetable_id": record.id,
            "status": record.status,
            "solver_status": record.solver_status,
            "academic_year": record.academic_year,
            "classes_scheduled": len(class_inputs),
            "teachers_in_assignments": len({item["teacher_id"] for item in entries}),
            "total_lessons": len(entries),
            "validation": validation,
            "note": (
                "This is a DRAFT. Review it and obtain school approval before "
                "treating it as the official timetable."
            ),
        }
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Timetable generation failed safely: {type(exc).__name__}: {exc}",
        ) from exc


def _require_timetable_review_access(current_user):
    """Allow only authorised academic reviewers to access timetable drafts."""
    allowed_roles = {
        "hod",
        "hod_academics",
        "principal",
        "deputy_principal",
        "system_admin",
    }

    role = str(getattr(current_user, "role", "")).strip().lower()

    if role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="Academic management access required.",
        )

    return current_user



@router.post("/{timetable_id}/publish")
def publish_timetable(
    timetable_id: int,
    db: Session = Depends(main.get_db),
    current_user=Depends(main.get_current_user),
):
    """Approve and publish a validated timetable."""

    allowed_roles = {
        "hod",
        "hod_academics",
        "principal",
        "system_admin",
    }

    role = str(getattr(current_user, "role", "")).strip().lower()

    if role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="Only HOD Academics or authorised management can publish timetables.",
        )

    record = db.get(TimetableSchedule, timetable_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Timetable not found.",
        )

    if record.status != "DRAFT":
        raise HTTPException(
            status_code=409,
            detail=f"Only DRAFT timetables can be published. Current status: {record.status}.",
        )

    payload = _schedule_payload(db, record)
    validation = payload.get("validation", {})

    if not isinstance(validation, dict) or validation.get("valid") is not True:
        raise HTTPException(
            status_code=422,
            detail="This timetable has not passed independent validation.",
        )

    entries = payload.get("entries", [])

    if not isinstance(entries, list) or not entries:
        raise HTTPException(
            status_code=422,
            detail="Cannot publish a timetable with no lessons.",
        )

    published_at = datetime.utcnow().isoformat() + "Z"

    payload["status"] = "PUBLISHED"
    payload["published_at"] = published_at
    payload["published_by"] = {
        "user_id": current_user.id,
        "username": current_user.username,
        "role": role,
    }

    record.status = "PUBLISHED"
    record.payload = json.dumps(payload, ensure_ascii=False)

    try:
        db.commit()
        db.refresh(record)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not publish the timetable. No changes were saved.",
        ) from exc

    return {
        "message": "Timetable successfully approved and published.",
        "timetable_id": record.id,
        "status": record.status,
        "academic_year": record.academic_year,
        "total_lessons": len(entries),
        "published_at": published_at,
        "published_by": current_user.username,
    }


@router.get("")
def list_timetables(
    db: Session = Depends(main.get_db),
    current_user=Depends(main.get_current_user),
):
    _require_timetable_review_access(current_user)

    records = (
        db.query(TimetableSchedule)
        .order_by(TimetableSchedule.created_at.desc())
        .all()
    )

    return [
        {
            "id": item.id,
            "status": item.status,
            "solver_status": item.solver_status,
            "academic_year": item.academic_year,
            "created_at": (
                item.created_at.isoformat()
                if item.created_at else None
            ),
        }
        for item in records
    ]


@router.get("/{timetable_id}")
def get_timetable(
    timetable_id: int,
    db: Session = Depends(main.get_db),
    current_user=Depends(main.get_current_user),
):
    _require_timetable_review_access(current_user)

    record = db.get(TimetableSchedule, timetable_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Timetable not found.",
        )

    payload = _schedule_payload(db, record)

    return {
        "id": record.id,
        "status": record.status,
        "solver_status": record.solver_status,
        "academic_year": record.academic_year,
        "created_at": (
            record.created_at.isoformat()
            if record.created_at else None
        ),
        **payload,
    }


@router.get("/{timetable_id}/class/{class_id}/pdf")
def class_timetable_pdf(
    timetable_id: int,
    class_id: int,
    db: Session = Depends(main.get_db),
    current_user=Depends(main.get_current_user),
):
    _require_timetable_review_access(current_user)

    record = db.get(TimetableSchedule, timetable_id)
    if not record:
        raise HTTPException(status_code=404, detail="Timetable not found.")
    payload = _schedule_payload(db, record)
    class_data = next(
        (item for item in payload["classes"] if item["class_id"] == class_id),
        None,
    )
    if not class_data:
        raise HTTPException(status_code=404, detail="Class not found in this timetable.")
    entries = [item for item in payload["entries"] if item["class_id"] == class_id]
    subtitle = f"{class_data['class_name']}  |  Academic Year: {class_data.get('academic_year') or record.academic_year or 'Not specified'}"
    pdf = _pdf_bytes(
        f"{class_data['class_name']} Timetable",
        subtitle,
        entries,
        "class",
    )
    filename = f"SEA_{class_data['class_name'].replace(' ', '_')}_Timetable.pdf"
    return _pdf_response(pdf, filename)


@router.get("/{timetable_id}/teacher/{teacher_id}/pdf")
def teacher_timetable_pdf(
    timetable_id: int,
    teacher_id: int,
    db: Session = Depends(main.get_db),
    current_user=Depends(main.get_current_user),
):
    role = str(getattr(current_user, "role", "")).strip().lower()

    management_roles = {
        "hod",
        "hod_academics",
        "principal",
        "deputy_principal",
        "system_admin",
    }

    if role == "teacher":
        linked_teacher_id = getattr(current_user, "teacher_id", None)

        if linked_teacher_id is None or int(linked_teacher_id) != teacher_id:
            raise HTTPException(
                status_code=403,
                detail="You can only download your own teacher timetable.",
            )
    elif role not in management_roles:
        raise HTTPException(
            status_code=403,
            detail="Academic timetable access required.",
        )

    record = db.get(TimetableSchedule, timetable_id)
    if not record:
        raise HTTPException(status_code=404, detail="Timetable not found.")
    payload = _schedule_payload(db, record)
    entries = [item for item in payload["entries"] if item["teacher_id"] == teacher_id]
    if not entries:
        raise HTTPException(status_code=404, detail="No timetable lessons found for this teacher.")
    teacher_name = entries[0]["teacher_name"]
    pdf = _pdf_bytes(
        f"{teacher_name} Timetable",
        f"TEACHER: {teacher_name}  |  Academic Year: {record.academic_year or 'Not specified'}",
        entries,
        "teacher",
    )
    filename = f"SEA_Teacher_{teacher_id}_Timetable.pdf"
    return _pdf_response(pdf, filename)
