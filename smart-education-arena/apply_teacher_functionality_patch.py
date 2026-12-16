#!/usr/bin/env python3
"""Apply the additive SEA Teacher Functionality Patch safely."""
from pathlib import Path
from datetime import datetime
import shutil
import sys

ROOT = Path(__file__).resolve().parent
PAYLOAD = ROOT / "payload"
BACKUP = ROOT / ("SEA_TEACHER_PATCH_BACKUP_" + datetime.now().strftime("%Y%m%d_%H%M%S"))

def require(path, text, label):
    if text not in path.read_text(encoding="utf-8"):
        raise RuntimeError(f"Cannot safely patch {label}: expected anchor not found.")

def main():
    project = Path.cwd()
    main_file = project / "main.py"
    teacher_file = project / "sea-frontend/src/components/TeacherDashboard.jsx"
    css_file = project / "sea-frontend/src/components/TeacherDashboard.css"
    for p in (main_file, teacher_file, css_file):
        if not p.exists():
            raise SystemExit(f"Run this installer from your SEA project root. Missing: {p}")

    source = main_file.read_text(encoding="utf-8")
    model_fragment = (PAYLOAD / "teacher_models.fragment.py").read_text(encoding="utf-8")
    api_fragment = (PAYLOAD / "teacher_api.fragment.py").read_text(encoding="utf-8")

    if "class TeacherAttendanceRecord(Base):" not in source:
        require(main_file, "Base.metadata.create_all(bind=engine)", "database model insertion")
        source = source.replace(
            "Base.metadata.create_all(bind=engine)",
            model_fragment + "\n\nBase.metadata.create_all(bind=engine)",
            1,
        )
    if '@app.get("/teacher/me/operations/attendance")' not in source:
        if "def _get_linked_teacher(current_user, db):" not in source:
            raise RuntimeError("Teacher authentication helper not found; no files changed.")
        source = source.rstrip() + "\n\n" + api_fragment + "\n"

    new_frontend = (PAYLOAD / "TeacherDashboard.jsx").read_text(encoding="utf-8")
    old_frontend = teacher_file.read_text(encoding="utf-8")
    if "function TeacherOperations(" not in old_frontend:
        if 'function TeacherWorkspace({ selected, assignments, students, timetable, onBack }) {' not in old_frontend:
            raise RuntimeError("Teacher dashboard structure differs from the inspected project; no files changed.")

    BACKUP.mkdir(exist_ok=True)
    for p in (main_file, teacher_file, css_file):
        dest = BACKUP / p.relative_to(project)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)

    main_file.write_text(source, encoding="utf-8")
    if "function TeacherOperations(" not in old_frontend:
        teacher_file.write_text(new_frontend, encoding="utf-8")
    css_addition = (PAYLOAD / "TeacherDashboard.css.append").read_text(encoding="utf-8")
    css_current = css_file.read_text(encoding="utf-8")
    if "Teacher operations patch: forms and editable records" not in css_current:
        css_file.write_text(css_current.rstrip() + "\n\n" + css_addition + "\n", encoding="utf-8")

    print("SEA Teacher Functionality Patch installed.")
    print(f"Backup: {BACKUP}")
    print("Added teacher-scoped attendance, assessments/marks, and homework APIs.")
    print("Updated teacher workspace actions and forms.")
    print("Existing admissions, student activation, and student dashboard files were not overwritten.")
    print("Restart the backend and frontend, then test with a teacher account.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"PATCH NOT COMPLETED: {exc}", file=sys.stderr)
        raise SystemExit(1)
