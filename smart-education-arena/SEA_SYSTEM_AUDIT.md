# SMART EDUCATION ARENA — COMPLETE SYSTEM AUDIT

Generated: 2026-11-30T20:02:22.709736

Project root: `/workspaces/smart-Education-arena/smart-education-arena`

Purpose: Technical discovery before major dashboard development.


## 1. PROJECT OVERVIEW


- Total inspected source/configuration files: 46
- Git branch/status:

```text
## main...origin/main
?? ../SEA_PHASE1_BACKUP/
?? ../smart-education-arena.zip
?? ./
?? ../timetable_engine.py
```
- Latest commits:

```text
5ec8425 Initial commit
```


## 2. COMPLETE PROJECT FILE TREE


- `academic_intelligence.py`
- `add_examination_management.py`
- `allocate_teachers.py`
- `apply_admin_dashboard.py`
- `balanced_teacher_distribution.py`
- `check_db.py`
- `class_curriculum.py`
- `create_first_admin.py`
- `integrate_sea_auth.py`
- `main.py`
- `main_backup.py`
- `mainmain.py`
- `patch_sea.py`
- `requirements.txt`
- `sea_staffing_setup.py`
- `source_teachers.py`
- `teacher_allocation_engine.py`
- `timetable_engine.py`
- `update_admin_visuals.py`
- `auth/__init__.py`
- `auth/models.py`
- `auth/routes.py`
- `auth/security.py`
- `auth/sessions.py`
- `sea-frontend/README.md`
- `sea-frontend/eslint.config.js`
- `sea-frontend/index.html`
- `sea-frontend/package-lock.json`
- `sea-frontend/package.json`
- `sea-frontend/vite.config.js`
- `sea-frontend/src/App.before-auth-build.css`
- `sea-frontend/src/App.before-auth-build.jsx`
- `sea-frontend/src/App.before-auth-integration.jsx`
- `sea-frontend/src/App.css`
- `sea-frontend/src/App.jsx`
- `sea-frontend/src/App.login-backup.jsx`
- `sea-frontend/src/App.pre-redesign.css`
- `sea-frontend/src/App.pre-redesign.jsx`
- `sea-frontend/src/App_backup.css`
- `sea-frontend/src/App_backup.jsx`
- `sea-frontend/src/index.css`
- `sea-frontend/src/main.jsx`
- `sea-frontend/src/components/TeacherDashboard.css`
- `sea-frontend/src/components/TeacherDashboard.jsx`
- `sea-frontend/src/components/TimetableManagement.css`
- `sea-frontend/src/components/TimetableManagement.jsx`


## 3. PROJECT ROOT FILES



### requirements.txt
```text

fastapi
uvicorn[standard]
sqlalchemy
reportlab>=4.0
ortools>=9.10

```


## 4. PYTHON BACKEND ARCHITECTURE



### `academic_intelligence.py`
**Imports:**
- `from class_curriculum import (
    ClassTrackAssignment,
    ClassSubjectAllocation,
)`
- `from collections import defaultdict`
- `from fastapi import APIRouter, Depends`
- `from main import (
    get_db,
    Teacher,
    Student,
    SchoolClass,
    Subject,
    TeacherAssignment,
    TeacherSubjectQualification,
    Pathway,
    PathwayTrack,
)`
- `from main import TrackSubject`
- `from sqlalchemy import select`
- `from sqlalchemy.orm import Session`

**Classes and functions:**
- FunctionDef: load_school_data (line 35)
- FunctionDef: build_indexes (line 71)
- FunctionDef: _group (line 116)
- FunctionDef: class_curriculum_record (line 123)
- FunctionDef: academic_overview (line 185)
- FunctionDef: academic_structure (line 251)
- FunctionDef: curriculum_monitoring (line 313)
- FunctionDef: teacher_workloads (line 342)
- FunctionDef: academic_validation (line 441)
- FunctionDef: report (line 447)

**Detected API routes:**
- `router.get("/overview") -> academic_overview (line 185)`
- `router.get("/structure") -> academic_structure (line 251)`
- `router.get("/curriculum") -> curriculum_monitoring (line 313)`
- `router.get("/teacher-workloads") -> teacher_workloads (line 342)`
- `router.get("/validation") -> academic_validation (line 441)`

### `add_examination_management.py`
**Imports:**
- `from pathlib import Path`
- `import shutil`

**Classes and functions:**
- FunctionDef: replace_once (line 13)

**Detected API routes:**

### `allocate_teachers.py`
**Imports:**
- `from class_curriculum import ClassSubjectAllocation`
- `from collections import defaultdict`
- `from main import (
    SessionLocal,
    Teacher,
    Subject,
    SchoolClass,
    TeacherAssignment,
    TeacherSubjectQualification,
)`

**Classes and functions:**
- FunctionDef: allocate_teachers (line 14)

**Detected API routes:**

### `apply_admin_dashboard.py`
**Imports:**
- `from pathlib import Path`
- `import re`
- `import shutil`

**Classes and functions:**
- FunctionDef: require (line 17)

**Detected API routes:**

### `balanced_teacher_distribution.py`
**Imports:**
- `from class_curriculum import ClassSubjectAllocation`
- `from collections import defaultdict`
- `from main import (
    SessionLocal, Teacher, Subject, SchoolClass, TeacherAssignment
)`

**Classes and functions:**

**Detected API routes:**

### `check_db.py`
**Imports:**
- `import sqlite3`

**Classes and functions:**

**Detected API routes:**

### `class_curriculum.py`
**Imports:**
- `from fastapi import APIRouter, Depends, HTTPException`
- `from main import (
    Base, engine, get_db, SchoolClass, Pathway,
    PathwayTrack, Subject, TrackSubject
)`
- `from pydantic import BaseModel`
- `from sqlalchemy import Integer, String, ForeignKey, UniqueConstraint`
- `from sqlalchemy.orm import Mapped, mapped_column`

**Classes and functions:**
- ClassDef: ClassTrackAssignment (line 14)
- ClassDef: ClassSubjectAllocation (line 26)
- ClassDef: ElectiveRequest (line 46)
- FunctionDef: assign_track (line 51)
- FunctionDef: add_elective (line 125)
- FunctionDef: class_curriculum (line 187)

**Detected API routes:**
- `router.post("/classes/{class_id}/assign-track/{track_id}") -> assign_track (line 51)`
- `router.post("/classes/{class_id}/electives") -> add_elective (line 125)`
- `router.get("/classes/{class_id}/curriculum") -> class_curriculum (line 187)`

### `create_first_admin.py`
**Imports:**
- `from auth.models import User`
- `from auth.security import hash_password`
- `from getpass import getpass`
- `import main`

**Classes and functions:**

**Detected API routes:**

### `integrate_sea_auth.py`
**Imports:**
- `from pathlib import Path`
- `import re`
- `import sys`

**Classes and functions:**

**Detected API routes:**

### `main.py`
**Imports:**
- `from academic_intelligence import router as academic_intelligence_router`
- `from auth.models import User`
- `from auth.routes import get_current_user, router as auth_router`
- `from auth.sessions import LoginSession`
- `from class_curriculum import router as class_curriculum_router`
- `from datetime import date, datetime, timezone`
- `from fastapi import Depends, FastAPI, HTTPException, status`
- `from fastapi.middleware.cors import CORSMiddleware`
- `from pydantic import BaseModel, ConfigDict, Field`
- `from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    create_engine,
    select,
)`
- `from sqlalchemy.exc import IntegrityError, SQLAlchemyError`
- `from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker`
- `from timetable_engine import TimetableSchedule, _schedule_payload`
- `from timetable_engine import router as timetable_router`
- `from typing import Generator, Literal`
- `import re`

**Classes and functions:**
- ClassDef: Base (line 42)
- FunctionDef: utc_now (line 46)
- FunctionDef: get_db (line 51)
- FunctionDef: commit_or_raise_conflict (line 57)
- ClassDef: Teacher (line 79)
- ClassDef: AttendanceEvent (line 89)
- ClassDef: NoiseEvent (line 101)
- ClassDef: SchoolClass (line 113)
- ClassDef: Subject (line 125)
- ClassDef: Classroom (line 135)
- ClassDef: Student (line 142)
- ClassDef: TeacherAssignment (line 156)
- ClassDef: Examination (line 170)
- ClassDef: ExaminationClassLink (line 186)
- ClassDef: ExaminationSubjectLink (line 197)
- ClassDef: TeacherSubjectQualification (line 212)
- ClassDef: Pathway (line 234)
- ClassDef: PathwaySubject (line 251)
- ClassDef: PathwayTrack (line 271)
- ClassDef: TrackSubject (line 287)
- ClassDef: SubjectCombination (line 305)
- ClassDef: CombinationSubject (line 323)
- FunctionDef: migrate_existing_database (line 375)
- ClassDef: TeacherCreate (line 395)
- ClassDef: TeacherOut (line 401)
- ClassDef: AttendanceCreate (line 411)
- ClassDef: AttendanceOut (line 419)
- ClassDef: NoiseCreate (line 431)
- ClassDef: NoiseOut (line 440)
- ClassDef: SchoolClassCreate (line 452)
- ClassDef: SchoolClassOut (line 457)
- ClassDef: SubjectCreate (line 464)
- ClassDef: SubjectOut (line 469)
- ClassDef: StudentCreate (line 476)
- ClassDef: StudentOut (line 482)
- ClassDef: TeacherAssignmentCreate (line 492)
- ClassDef: TeacherAssignmentOut (line 498)
- ClassDef: TeacherQualificationCreate (line 512)
- ClassDef: TeacherQualificationOut (line 517)
- ClassDef: ExaminationCreate (line 527)
- ClassDef: ExaminationOut (line 539)
- ClassDef: PathwayCreate (line 582)
- ClassDef: PathwayOut (line 588)
- ClassDef: PathwaySubjectCreate (line 596)
- ClassDef: PathwaySubjectOut (line 601)
- FunctionDef: create_pathway (line 610)
- FunctionDef: list_pathways (line 637)
- FunctionDef: add_pathway_subject (line 646)
- FunctionDef: list_pathway_subjects (line 689)
- FunctionDef: home (line 713)
- FunctionDef: health (line 722)
- FunctionDef: create_teacher (line 733)
- FunctionDef: list_teachers (line 753)
- FunctionDef: record_attendance (line 762)
- FunctionDef: list_attendance (line 783)
- FunctionDef: record_noise (line 792)
- FunctionDef: list_noise_events (line 812)
- FunctionDef: create_class (line 821)
- FunctionDef: list_classes (line 844)
- FunctionDef: generate_subject_code (line 855)
- FunctionDef: create_subject (line 871)
- FunctionDef: list_subjects (line 893)
- FunctionDef: list_subjects (line 898)
- FunctionDef: generate_admission_number (line 907)
- FunctionDef: create_student (line 923)
- FunctionDef: list_students (line 974)
- FunctionDef: create_teacher_assignment (line 1004)
- FunctionDef: list_teacher_assignments (line 1060)
- FunctionDef: require_exam_management (line 1096)
- FunctionDef: examination_response (line 1104)
- FunctionDef: create_examination (line 1139)
- FunctionDef: list_examinations (line 1209)
- FunctionDef: create_teacher_qualification (line 1235)
- FunctionDef: list_teacher_qualifications (line 1325)
- ClassDef: PathwayTrackCreate (line 1362)
- ClassDef: PathwayTrackOut (line 1368)
- FunctionDef: create_pathway_track (line 1384)
- FunctionDef: list_pathway_tracks (line 1425)
- FunctionDef: get_pathway_track (line 1443)
- ClassDef: TrackSubjectCreate (line 1458)
- ClassDef: TrackSubjectOut (line 1463)
- FunctionDef: add_track_subject (line 1477)
- FunctionDef: list_track_subjects (line 1517)
- ClassDef: SubjectCombinationCreate (line 1535)
- ClassDef: SubjectCombinationOut (line 1541)
- FunctionDef: create_subject_combination (line 1557)
- FunctionDef: list_subject_combinations (line 1597)
- ClassDef: CombinationSubjectCreate (line 1615)
- ClassDef: CombinationSubjectOut (line 1620)
- FunctionDef: add_combination_subject (line 1634)
- FunctionDef: list_combination_subjects (line 1698)
- FunctionDef: validate_subject_combination (line 1715)
- FunctionDef: _get_linked_teacher (line 1759)
- FunctionDef: teacher_dashboard_profile (line 1787)
- FunctionDef: teacher_dashboard_assignments (line 1802)
- FunctionDef: teacher_dashboard_students (line 1831)
- FunctionDef: teacher_dashboard_attendance (line 1868)
- FunctionDef: teacher_dashboard_timetable (line 1895)

**Detected API routes:**
- `app.post("/pathways", response_model=PathwayOut, status_code=status.HTTP_201_CREATED) -> create_pathway (line 610)`
- `app.get("/pathways", response_model=list[PathwayOut]) -> list_pathways (line 637)`
- `app.post(
    "/pathways/{pathway_id}/subjects",
    response_model=PathwaySubjectOut,
    status_code=status.HTTP_201_CREATED,
) -> add_pathway_subject (line 646)`
- `app.get(
    "/pathways/{pathway_id}/subjects",
    response_model=list[PathwaySubjectOut],
) -> list_pathway_subjects (line 689)`
- `app.get("/") -> home (line 713)`
- `app.get("/health") -> health (line 722)`
- `app.post("/teachers", response_model=TeacherOut, status_code=status.HTTP_201_CREATED) -> create_teacher (line 733)`
- `app.get("/teachers", response_model=list[TeacherOut]) -> list_teachers (line 753)`
- `app.post("/hardware/attendance", response_model=AttendanceOut, status_code=status.HTTP_201_CREATED) -> record_attendance (line 762)`
- `app.get("/hardware/attendance", response_model=list[AttendanceOut]) -> list_attendance (line 783)`
- `app.post("/hardware/noise", response_model=NoiseOut, status_code=status.HTTP_201_CREATED) -> record_noise (line 792)`
- `app.get("/hardware/noise", response_model=list[NoiseOut]) -> list_noise_events (line 812)`
- `app.post("/classes", response_model=SchoolClassOut, status_code=status.HTTP_201_CREATED) -> create_class (line 821)`
- `app.get("/classes", response_model=list[SchoolClassOut]) -> list_classes (line 844)`
- `app.post("/subjects", response_model=SubjectOut, status_code=status.HTTP_201_CREATED) -> create_subject (line 871)`
- `app.get("/subjects", response_model=list[SubjectOut]) -> list_subjects (line 893)`
- `app.get("/subjects", response_model=list[SubjectOut]) -> list_subjects (line 898)`
- `app.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED) -> create_student (line 923)`
- `app.get("/students", response_model=list[StudentOut]) -> list_students (line 974)`
- `app.post(
    "/teacher-assignments",
    response_model=TeacherAssignmentOut,
    status_code=status.HTTP_201_CREATED,
) -> create_teacher_assignment (line 1004)`
- `app.get("/teacher-assignments", response_model=list[TeacherAssignmentOut]) -> list_teacher_assignments (line 1060)`
- `app.post(
    "/examinations",
    response_model=ExaminationOut,
    status_code=status.HTTP_201_CREATED,
) -> create_examination (line 1139)`
- `app.get("/examinations", response_model=list[ExaminationOut]) -> list_examinations (line 1209)`
- `app.post(
    "/teacher-qualifications",
    response_model=TeacherQualificationOut,
    status_code=status.HTTP_201_CREATED,
) -> create_teacher_qualification (line 1235)`
- `app.get(
    "/teachers/{teacher_id}/qualifications",
    response_model=list[TeacherQualificationOut],
) -> list_teacher_qualifications (line 1325)`
- `app.post(
    "/pathways/{pathway_id}/tracks",
    response_model=PathwayTrackOut,
    status_code=status.HTTP_201_CREATED,
) -> create_pathway_track (line 1384)`
- `app.get(
    "/pathways/{pathway_id}/tracks",
    response_model=list[PathwayTrackOut],
) -> list_pathway_tracks (line 1425)`
- `app.get("/tracks/{track_id}", response_model=PathwayTrackOut) -> get_pathway_track (line 1443)`
- `app.post(
    "/tracks/{track_id}/subjects",
    response_model=TrackSubjectOut,
    status_code=status.HTTP_201_CREATED,
) -> add_track_subject (line 1477)`
- `app.get(
    "/tracks/{track_id}/subjects",
    response_model=list[TrackSubjectOut],
) -> list_track_subjects (line 1517)`
- `app.post(
    "/tracks/{track_id}/combinations",
    response_model=SubjectCombinationOut,
    status_code=status.HTTP_201_CREATED,
) -> create_subject_combination (line 1557)`
- `app.get(
    "/tracks/{track_id}/combinations",
    response_model=list[SubjectCombinationOut],
) -> list_subject_combinations (line 1597)`
- `app.post(
    "/combinations/{combination_id}/subjects",
    response_model=CombinationSubjectOut,
    status_code=status.HTTP_201_CREATED,
) -> add_combination_subject (line 1634)`
- `app.get(
    "/combinations/{combination_id}/subjects",
    response_model=list[CombinationSubjectOut],
) -> list_combination_subjects (line 1698)`
- `app.get("/combinations/{combination_id}/validate") -> validate_subject_combination (line 1715)`
- `app.get("/teacher/me") -> teacher_dashboard_profile (line 1787)`
- `app.get("/teacher/me/assignments") -> teacher_dashboard_assignments (line 1802)`
- `app.get("/teacher/me/students") -> teacher_dashboard_students (line 1831)`
- `app.get("/teacher/me/attendance") -> teacher_dashboard_attendance (line 1868)`
- `app.get("/teacher/me/timetable") -> teacher_dashboard_timetable (line 1895)`

### `main_backup.py`
**Imports:**
- `from datetime import datetime, timezone`
- `from fastapi import FastAPI, Depends, HTTPException`
- `from fastapi.middleware.cors import CORSMiddleware`
- `from pydantic import BaseModel, ConfigDict, Field`
- `from sqlalchemy import (
    create_engine,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    select,
)`
- `from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    Session,
    sessionmaker,
)`
- `from typing import Literal`

**Classes and functions:**
- ClassDef: Base (line 44)
- FunctionDef: get_db (line 48)
- FunctionDef: utc_now (line 53)
- ClassDef: Teacher (line 61)
- ClassDef: AttendanceEvent (line 77)
- ClassDef: NoiseEvent (line 95)
- ClassDef: TeacherCreate (line 119)
- ClassDef: TeacherOut (line 125)
- ClassDef: AttendanceCreate (line 135)
- ClassDef: AttendanceOut (line 143)
- ClassDef: NoiseCreate (line 155)
- ClassDef: NoiseOut (line 164)
- FunctionDef: home (line 203)
- FunctionDef: health (line 212)
- FunctionDef: create_teacher (line 221)
- FunctionDef: list_teachers (line 246)
- FunctionDef: record_attendance (line 261)
- FunctionDef: list_attendance (line 293)
- FunctionDef: record_noise (line 310)
- FunctionDef: list_noise_events (line 337)

**Detected API routes:**
- `app.get("/") -> home (line 203)`
- `app.get("/health") -> health (line 212)`
- `app.post("/teachers", response_model=TeacherOut, status_code=201) -> create_teacher (line 221)`
- `app.get("/teachers", response_model=list[TeacherOut]) -> list_teachers (line 246)`
- `app.post(
    "/hardware/attendance",
    response_model=AttendanceOut,
    status_code=201,
) -> record_attendance (line 261)`
- `app.get(
    "/hardware/attendance",
    response_model=list[AttendanceOut],
) -> list_attendance (line 293)`
- `app.post(
    "/hardware/noise",
    response_model=NoiseOut,
    status_code=201,
) -> record_noise (line 310)`
- `app.get("/hardware/noise", response_model=list[NoiseOut]) -> list_noise_events (line 337)`

### `mainmain.py`
**Imports:**
- `from datetime import datetime, timezone`
- `from fastapi import Depends, FastAPI, HTTPException, status`
- `from fastapi.middleware.cors import CORSMiddleware`
- `from pydantic import BaseModel, ConfigDict, Field`
- `from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    create_engine,
    select,
)`
- `from sqlalchemy.exc import IntegrityError, SQLAlchemyError`
- `from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker`
- `from typing import Generator, Literal`

**Classes and functions:**
- ClassDef: Base (line 40)
- FunctionDef: utc_now (line 44)
- FunctionDef: get_db (line 49)
- FunctionDef: commit_or_raise_conflict (line 55)
- ClassDef: Teacher (line 77)
- ClassDef: AttendanceEvent (line 87)
- ClassDef: NoiseEvent (line 99)
- ClassDef: SchoolClass (line 111)
- ClassDef: Subject (line 123)
- ClassDef: Student (line 132)
- ClassDef: TeacherAssignment (line 142)
- ClassDef: TeacherCreate (line 163)
- ClassDef: TeacherOut (line 169)
- ClassDef: AttendanceCreate (line 179)
- ClassDef: AttendanceOut (line 187)
- ClassDef: NoiseCreate (line 199)
- ClassDef: NoiseOut (line 208)
- ClassDef: SchoolClassCreate (line 220)
- ClassDef: SchoolClassOut (line 225)
- ClassDef: SubjectCreate (line 232)
- ClassDef: SubjectOut (line 237)
- ClassDef: StudentCreate (line 244)
- ClassDef: StudentOut (line 250)
- ClassDef: TeacherAssignmentCreate (line 260)
- ClassDef: TeacherAssignmentOut (line 266)
- FunctionDef: home (line 300)
- FunctionDef: health (line 309)
- FunctionDef: create_teacher (line 320)
- FunctionDef: list_teachers (line 340)
- FunctionDef: record_attendance (line 349)
- FunctionDef: list_attendance (line 370)
- FunctionDef: record_noise (line 379)
- FunctionDef: list_noise_events (line 399)
- FunctionDef: create_class (line 408)
- FunctionDef: list_classes (line 431)
- FunctionDef: create_subject (line 442)
- FunctionDef: list_subjects (line 460)
- FunctionDef: create_student (line 469)
- FunctionDef: list_students (line 500)
- FunctionDef: create_teacher_assignment (line 530)
- FunctionDef: list_teacher_assignments (line 574)

**Detected API routes:**
- `app.get("/") -> home (line 300)`
- `app.get("/health") -> health (line 309)`
- `app.post("/teachers", response_model=TeacherOut, status_code=status.HTTP_201_CREATED) -> create_teacher (line 320)`
- `app.get("/teachers", response_model=list[TeacherOut]) -> list_teachers (line 340)`
- `app.post("/hardware/attendance", response_model=AttendanceOut, status_code=status.HTTP_201_CREATED) -> record_attendance (line 349)`
- `app.get("/hardware/attendance", response_model=list[AttendanceOut]) -> list_attendance (line 370)`
- `app.post("/hardware/noise", response_model=NoiseOut, status_code=status.HTTP_201_CREATED) -> record_noise (line 379)`
- `app.get("/hardware/noise", response_model=list[NoiseOut]) -> list_noise_events (line 399)`
- `app.post("/classes", response_model=SchoolClassOut, status_code=status.HTTP_201_CREATED) -> create_class (line 408)`
- `app.get("/classes", response_model=list[SchoolClassOut]) -> list_classes (line 431)`
- `app.post("/subjects", response_model=SubjectOut, status_code=status.HTTP_201_CREATED) -> create_subject (line 442)`
- `app.get("/subjects", response_model=list[SubjectOut]) -> list_subjects (line 460)`
- `app.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED) -> create_student (line 469)`
- `app.get("/students", response_model=list[StudentOut]) -> list_students (line 500)`
- `app.post(
    "/teacher-assignments",
    response_model=TeacherAssignmentOut,
    status_code=status.HTTP_201_CREATED,
) -> create_teacher_assignment (line 530)`
- `app.get("/teacher-assignments", response_model=list[TeacherAssignmentOut]) -> list_teacher_assignments (line 574)`

### `patch_sea.py`
**Imports:**
- `from pathlib import Path`
- `import re`
- `import shutil`

**Classes and functions:**

**Detected API routes:**

### `sea_staffing_setup.py`
**Imports:**
- `from class_curriculum import ClassSubjectAllocation`
- `from collections import defaultdict`
- `from main import (
    SessionLocal,
    Teacher,
    Subject,
    SchoolClass,
    TeacherSubjectQualification,
    TeacherAssignment,
)`
- `import argparse`

**Classes and functions:**
- FunctionDef: weekly_periods (line 99)
- FunctionDef: main (line 107)

**Detected API routes:**

### `source_teachers.py`
**Imports:**
- `from main import SessionLocal, Teacher, Subject`
- `from sqlalchemy import text`

**Classes and functions:**

**Detected API routes:**

### `teacher_allocation_engine.py`
**Imports:**
- `from collections import defaultdict`
- `from main import engine`
- `from sqlalchemy import text`
- `import argparse`

**Classes and functions:**
- FunctionDef: fetch_data (line 39)
- FunctionDef: main (line 77)

**Detected API routes:**

### `timetable_engine.py`
**Imports:**
- `from __future__ import annotations`
- `from class_curriculum import ClassSubjectAllocation`
- `from datetime import datetime`
- `from fastapi import APIRouter, Body, Depends, HTTPException`
- `from fastapi.responses import StreamingResponse`
- `from ortools.sat.python import cp_model`
- `from pathlib import Path`
- `from reportlab.lib import colors`
- `from reportlab.lib.enums import TA_CENTER, TA_LEFT`
- `from reportlab.lib.pagesizes import A4, landscape`
- `from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle`
- `from reportlab.lib.units import mm`
- `from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage,
    KeepTogether,
)`
- `from sqlalchemy import Column, DateTime, Integer, String, Text`
- `from sqlalchemy.orm import Session`
- `from typing import Any`
- `from xml.sax.saxutils import escape`
- `import colorsys`
- `import io`
- `import json`
- `import main`

**Classes and functions:**
- ClassDef: TimetableSchedule (line 83)
- FunctionDef: _teacher_name (line 98)
- FunctionDef: _subject_code (line 102)
- FunctionDef: _subject_name (line 106)
- FunctionDef: _get_curriculum_rows (line 110)
- FunctionDef: _build_inputs (line 118)
- FunctionDef: _solve (line 281)
- FunctionDef: _validate (line 369)
- FunctionDef: _schedule_payload (line 414)
- FunctionDef: _subject_colour (line 421)
- FunctionDef: _pdf_bytes (line 429)
- FunctionDef: _pdf_response (line 621)
- FunctionDef: generate_timetable (line 630)
- FunctionDef: list_timetables (line 713)
- FunctionDef: get_timetable (line 729)
- FunctionDef: class_timetable_pdf (line 745)
- FunctionDef: teacher_timetable_pdf (line 773)

**Detected API routes:**
- `router.post("/generate") -> generate_timetable (line 630)`
- `router.get("") -> list_timetables (line 713)`
- `router.get("/{timetable_id}") -> get_timetable (line 729)`
- `router.get("/{timetable_id}/class/{class_id}/pdf") -> class_timetable_pdf (line 745)`
- `router.get("/{timetable_id}/teacher/{teacher_id}/pdf") -> teacher_timetable_pdf (line 773)`

### `update_admin_visuals.py`
**Imports:**
- `from pathlib import Path`
- `import shutil`

**Classes and functions:**

**Detected API routes:**

### `auth/__init__.py`
**Imports:**

**Classes and functions:**

**Detected API routes:**

### `auth/models.py`
**Imports:**
- `from datetime import datetime, timezone`
- `from main import Base`
- `from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
)`
- `from sqlalchemy.orm import Mapped, mapped_column`

**Classes and functions:**
- FunctionDef: auth_utc_now (line 15)
- ClassDef: User (line 19)

**Detected API routes:**

### `auth/routes.py`
**Imports:**
- `from auth.models import User`
- `from auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)`
- `from auth.sessions import LoginSession`
- `from datetime import datetime, timedelta, timezone`
- `from fastapi import APIRouter, Depends, HTTPException, Request, Response`
- `from main import SessionLocal, get_db, Teacher`
- `from pydantic import BaseModel, Field`
- `from sqlalchemy.orm import Session`
- `import secrets`

**Classes and functions:**
- ClassDef: RegisterRequest (line 25)
- ClassDef: LoginRequest (line 31)
- ClassDef: ApprovalRequest (line 36)
- ClassDef: ChangePasswordRequest (line 40)
- FunctionDef: user_data (line 46)
- FunctionDef: get_current_user (line 59)
- FunctionDef: require_management (line 102)
- FunctionDef: register (line 109)
- FunctionDef: login (line 138)
- FunctionDef: teacher_change_password (line 246)
- FunctionDef: logout (line 308)
- FunctionDef: me (line 330)
- FunctionDef: pending_accounts (line 335)
- FunctionDef: approve_user (line 344)

**Detected API routes:**
- `router.post("/register") -> register (line 109)`
- `router.post("/login") -> login (line 138)`
- `router.post("/teacher/change-password") -> teacher_change_password (line 246)`
- `router.post("/logout") -> logout (line 308)`
- `router.get("/me") -> me (line 330)`
- `router.get("/pending") -> pending_accounts (line 335)`
- `router.post("/users/{user_id}/approve") -> approve_user (line 344)`

### `auth/security.py`
**Imports:**
- `from datetime import datetime, timedelta, timezone`
- `from pwdlib import PasswordHash`
- `import jwt`
- `import os`
- `import secrets`

**Classes and functions:**
- FunctionDef: hash_password (line 11)
- FunctionDef: verify_password (line 14)
- FunctionDef: create_access_token (line 17)
- FunctionDef: decode_access_token (line 32)

**Detected API routes:**

### `auth/sessions.py`
**Imports:**
- `from datetime import datetime, timezone`
- `from main import Base`
- `from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
)`
- `from sqlalchemy.orm import Mapped, mapped_column`

**Classes and functions:**
- FunctionDef: session_utc_now (line 15)
- ClassDef: LoginSession (line 19)

**Detected API routes:**


## 5. FRONTEND ARCHITECTURE



### package.json
```text
{
  "name": "sea-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint .",
    "preview": "vite preview"
  },
  "dependencies": {
    "lucide-react": "^1.82.0",
    "react": "^19.2.8",
    "react-dom": "^19.2.8"
  },
  "devDependencies": {
    "@eslint/js": "^10.0.1",
    "@types/react": "^19.2.18",
    "@types/react-dom": "^19.2.7",
    "@vitejs/plugin-react": "^6.1.1",
    "eslint": "^10.10.0",
    "eslint-plugin-react-hooks": "^7.1.1",
    "eslint-plugin-react-refresh": "^0.5.6",
    "globals": "^17.12.0",
    "vite": "^8.3.0"
  }
}

```

### vite.config.js
```text

import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    proxy: {
      '/auth': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/health': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/teachers': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/hardware': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/classes': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/subjects': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/students': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/timetable': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/teacher-assignments': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})

```

### index.html
```text
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>sea-frontend</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>

```

### Frontend API and navigation references

#### `sea-frontend/src/App.before-auth-build.jsx`
- 228: fetch(`${API}/health`),
- 230: fetch(`${API}/teachers`),
- 232: fetch(`${API}/hardware/attendance`),
- 234: fetch(`${API}/hardware/noise`),
- 235: fetch(`${API}/classes`),
- 236: fetch(`${API}/subjects`),
- 237: fetch(`${API}/students`),
- 238: fetch(`${API}/teacher-assignments`),
- 401: const response = await fetch(`${API}/teachers`, {
- 480: const response = await fetch(`${API}/${endpoint}`, {

#### `sea-frontend/src/App.before-auth-integration.jsx`
- 228: fetch(`${API}/health`),
- 230: fetch(`${API}/teachers`),
- 232: fetch(`${API}/hardware/attendance`),
- 234: fetch(`${API}/hardware/noise`),
- 235: fetch(`${API}/classes`),
- 236: fetch(`${API}/subjects`),
- 237: fetch(`${API}/students`),
- 238: fetch(`${API}/teacher-assignments`),
- 401: const response = await fetch(`${API}/teachers`, {
- 480: const response = await fetch(`${API}/${endpoint}`, {

#### `sea-frontend/src/App.jsx`
- 25: return fetch(url, {
- 501: const response = await fetch("/auth/pending", { credentials: "include" });
- 528: const response = await fetch(`/auth/users/${user.id}/approve`, {

#### `sea-frontend/src/App.login-backup.jsx`
- 203: fetch(`${API}/health`),
- 205: fetch(`${API}/teachers`),
- 207: fetch(`${API}/hardware/attendance`),
- 209: fetch(`${API}/hardware/noise`),
- 210: fetch(`${API}/classes`),
- 211: fetch(`${API}/subjects`),
- 212: fetch(`${API}/students`),
- 213: fetch(`${API}/teacher-assignments`),
- 376: const response = await fetch(`${API}/teachers`, {
- 455: const response = await fetch(`${API}/${endpoint}`, {

#### `sea-frontend/src/App.pre-redesign.jsx`
- 203: fetch(`${API}/health`),
- 205: fetch(`${API}/teachers`),
- 207: fetch(`${API}/hardware/attendance`),
- 209: fetch(`${API}/hardware/noise`),
- 210: fetch(`${API}/classes`),
- 211: fetch(`${API}/subjects`),
- 212: fetch(`${API}/students`),
- 213: fetch(`${API}/teacher-assignments`),
- 376: const response = await fetch(`${API}/teachers`, {
- 455: const response = await fetch(`${API}/${endpoint}`, {

#### `sea-frontend/src/App_backup.jsx`
- 97: fetch(`${API}/health`),
- 98: fetch(`${API}/teachers`),
- 99: fetch(`${API}/hardware/attendance`),
- 100: fetch(`${API}/hardware/noise`),
- 180: const response = await fetch(`${API}/teachers`, {

#### `sea-frontend/src/components/TeacherDashboard.jsx`
- 16: const response = await fetch(`${API}${path}`, {

#### `sea-frontend/src/components/TimetableManagement.jsx`
- 15: const API_BASE = import.meta.env.VITE_API_URL || "";
- 32: const response = await fetch(


## 6. DATABASE AND DATA MODELS



### `add_examination_management.py`
- Line 34: `__tablename__ = "examinations"`
- Line 36: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 37: `exam_name: Mapped[str] = mapped_column(String(120), nullable=False)`
- Line 38: `exam_type: Mapped[str] = mapped_column(String(20), nullable=False)`
- Line 39: `academic_year: Mapped[str] = mapped_column(String(20), nullable=False)`
- Line 40: `term: Mapped[int] = mapped_column(Integer, nullable=False)`
- Line 41: `start_date: Mapped[date] = mapped_column(Date, nullable=False)`
- Line 42: `end_date: Mapped[date] = mapped_column(Date, nullable=False)`
- Line 43: `max_marks: Mapped[float] = mapped_column(Float, nullable=False)`
- Line 44: `status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")`
- Line 45: `created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)`
- Line 46: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 50: `__tablename__ = "examination_classes"`
- Line 55: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 56: `examination_id: Mapped[int] = mapped_column(ForeignKey("examinations.id"), nullable=False, index=True)`
- Line 57: `class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False)`
- Line 61: `__tablename__ = "examination_subjects"`
- Line 66: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 67: `examination_id: Mapped[int] = mapped_column(ForeignKey("examinations.id"), nullable=False, index=True)`
- Line 68: `subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False)`

### `class_curriculum.py`
- Line 15: `__tablename__ = "class_track_assignments"`
- Line 17: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 18: `class_id: Mapped[int] = mapped_column(`
- Line 19: `ForeignKey("school_classes.id"), unique=True`
- Line 21: `track_id: Mapped[int] = mapped_column(`
- Line 22: `ForeignKey("pathway_tracks.id")`
- Line 27: `__tablename__ = "class_subject_allocations"`
- Line 33: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 34: `class_id: Mapped[int] = mapped_column(`
- Line 35: `ForeignKey("school_classes.id")`
- Line 37: `subject_id: Mapped[int] = mapped_column(`
- Line 38: `ForeignKey("subjects.id")`
- Line 40: `subject_type: Mapped[str] = mapped_column(String(20))`

### `main.py`
- Line 30: `engine = create_engine(`
- Line 80: `__tablename__ = "teachers"`
- Line 82: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 83: `employee_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)`
- Line 84: `full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)`
- Line 85: `email: Mapped[str | None] = mapped_column(String(150), nullable=True)`
- Line 86: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 90: `__tablename__ = "attendance_events"`
- Line 92: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 93: `teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), index=True, nullable=False)`
- Line 94: `sensor_id: Mapped[str] = mapped_column(String(50), nullable=False)`
- Line 95: `event_type: Mapped[str] = mapped_column(String(10), nullable=False)`
- Line 96: `classroom: Mapped[str] = mapped_column(String(100), nullable=False)`
- Line 97: `occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 98: `received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 102: `__tablename__ = "noise_events"`
- Line 104: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 105: `sensor_id: Mapped[str] = mapped_column(String(50), nullable=False)`
- Line 106: `classroom: Mapped[str] = mapped_column(String(100), nullable=False)`
- Line 107: `noise_db: Mapped[float] = mapped_column(Float, nullable=False)`
- Line 108: `threshold_db: Mapped[float] = mapped_column(Float, nullable=False)`
- Line 109: `buzzer_activated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)`
- Line 110: `occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 114: `__tablename__ = "school_classes"`
- Line 119: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 120: `class_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)`
- Line 121: `academic_year: Mapped[str] = mapped_column(String(20), nullable=False)`
- Line 122: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 126: `__tablename__ = "subjects"`
- Line 129: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 130: `subject_name: Mapped[str] = mapped_column("name", String(100), nullable=False, index=True)`
- Line 131: `subject_code: Mapped[str] = mapped_column("code", String(30), unique=True, nullable=False, index=True)`
- Line 132: `pathway: Mapped[str] = mapped_column(String(50), nullable=False, default="General")`
- Line 136: `__tablename__ = "classrooms"`
- Line 138: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 139: `name: Mapped[str] = mapped_column(String(100), nullable=False)`
- Line 143: `__tablename__ = "students"`
- Line 145: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 146: `admission_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)`
- Line 147: `full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)`
- Line 148: `photo_path: Mapped[str | None] = mapped_column(String(500), nullable=True)`
- Line 151: `classroom_id: Mapped[int | None] = mapped_column(Integer, nullable=True)`
- Line 152: `class_id: Mapped[int | None] = mapped_column(ForeignKey("school_classes.id"), nullable=True, index=True)`
- Line 153: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 157: `__tablename__ = "teacher_assignments"`
- Line 162: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 163: `teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)`
- Line 164: `class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)`
- Line 165: `subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False, index=True)`
- Line 166: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 171: `__tablename__ = "examinations"`
- Line 173: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 174: `exam_name: Mapped[str] = mapped_column(String(120), nullable=False)`
- Line 175: `exam_type: Mapped[str] = mapped_column(String(20), nullable=False)`
- Line 176: `academic_year: Mapped[str] = mapped_column(String(20), nullable=False)`
- Line 177: `term: Mapped[int] = mapped_column(Integer, nullable=False)`
- Line 178: `start_date: Mapped[date] = mapped_column(Date, nullable=False)`
- Line 179: `end_date: Mapped[date] = mapped_column(Date, nullable=False)`
- Line 180: `max_marks: Mapped[float] = mapped_column(Float, nullable=False)`
- Line 181: `status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")`
- Line 182: `created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)`
- Line 183: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 187: `__tablename__ = "examination_classes"`
- Line 192: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 193: `examination_id: Mapped[int] = mapped_column(ForeignKey("examinations.id"), nullable=False, index=True)`
- Line 194: `class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False)`
- Line 198: `__tablename__ = "examination_subjects"`
- Line 203: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 204: `examination_id: Mapped[int] = mapped_column(ForeignKey("examinations.id"), nullable=False, index=True)`
- Line 205: `subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False)`
- Line 213: `__tablename__ = "teacher_subject_qualifications"`
- Line 221: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 222: `teacher_id: Mapped[int] = mapped_column(`
- Line 223: `ForeignKey("teachers.id"), nullable=False, index=True`
- Line 225: `subject_id: Mapped[int] = mapped_column(`
- Line 226: `ForeignKey("subjects.id"), nullable=False, index=True`
- Line 228: `created_at: Mapped[datetime] = mapped_column(`
- Line 235: `__tablename__ = "pathways"`
- Line 241: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 242: `code: Mapped[str] = mapped_column(String(30), nullable=False)`
- Line 243: `name: Mapped[str] = mapped_column(String(100), nullable=False)`
- Line 244: `description: Mapped[str | None] = mapped_column(String(500), nullable=True)`
- Line 245: `is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)`
- Line 246: `created_at: Mapped[datetime] = mapped_column(`
- Line 252: `__tablename__ = "pathway_subjects"`
- Line 257: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 258: `pathway_id: Mapped[int] = mapped_column(`
- Line 259: `ForeignKey("pathways.id"), nullable=False, index=True`
- Line 261: `subject_id: Mapped[int] = mapped_column(`
- Line 262: `ForeignKey("subjects.id"), nullable=False, index=True`
- Line 264: `subject_type: Mapped[str] = mapped_column(`
- Line 272: `__tablename__ = "pathway_tracks"`
- Line 277: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 278: `pathway_id: Mapped[int] = mapped_column(`
- Line 279: `ForeignKey("pathways.id"), nullable=False, index=True`
- Line 281: `code: Mapped[str] = mapped_column(String(40), nullable=False)`
- Line 282: `name: Mapped[str] = mapped_column(String(120), nullable=False)`
- Line 283: `description: Mapped[str | None] = mapped_column(String(500), nullable=True)`
- Line 284: `is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)`
- Line 288: `__tablename__ = "track_subjects"`
- Line 293: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 294: `track_id: Mapped[int] = mapped_column(`
- Line 295: `ForeignKey("pathway_tracks.id"), nullable=False, index=True`
- Line 297: `subject_id: Mapped[int] = mapped_column(`
- Line 298: `ForeignKey("subjects.id"), nullable=False, index=True`
- Line 300: `subject_type: Mapped[str] = mapped_column(`
- Line 306: `__tablename__ = "subject_combinations"`
- Line 311: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 312: `track_id: Mapped[int] = mapped_column(`
- Line 313: `ForeignKey("pathway_tracks.id"), nullable=False, index=True`
- Line 315: `code: Mapped[str] = mapped_column(String(40), nullable=False)`
- Line 316: `name: Mapped[str] = mapped_column(String(150), nullable=False)`
- Line 317: `source_type: Mapped[str] = mapped_column(`
- Line 320: `is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)`
- Line 324: `__tablename__ = "combination_subjects"`
- Line 331: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 332: `combination_id: Mapped[int] = mapped_column(`
- Line 333: `ForeignKey("subject_combinations.id"), nullable=False, index=True`
- Line 335: `subject_id: Mapped[int] = mapped_column(`
- Line 336: `ForeignKey("subjects.id"), nullable=False, index=True`
- Line 338: `subject_type: Mapped[str] = mapped_column(`

### `main_backup.py`
- Line 32: `engine = create_engine(`
- Line 62: `__tablename__ = "teachers"`
- Line 64: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 65: `employee_code: Mapped[str] = mapped_column(`
- Line 68: `full_name: Mapped[str] = mapped_column(String(150))`
- Line 69: `email: Mapped[str | None] = mapped_column(`
- Line 72: `created_at: Mapped[datetime] = mapped_column(`
- Line 78: `__tablename__ = "attendance_events"`
- Line 80: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 81: `teacher_id: Mapped[int] = mapped_column(`
- Line 82: `ForeignKey("teachers.id"), index=True`
- Line 84: `sensor_id: Mapped[str] = mapped_column(String(50))`
- Line 85: `event_type: Mapped[str] = mapped_column(String(10))`
- Line 86: `classroom: Mapped[str] = mapped_column(String(100))`
- Line 87: `occurred_at: Mapped[datetime] = mapped_column(`
- Line 90: `received_at: Mapped[datetime] = mapped_column(`
- Line 96: `__tablename__ = "noise_events"`
- Line 98: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 99: `sensor_id: Mapped[str] = mapped_column(String(50))`
- Line 100: `classroom: Mapped[str] = mapped_column(String(100))`
- Line 101: `noise_db: Mapped[float] = mapped_column(Float)`
- Line 102: `threshold_db: Mapped[float] = mapped_column(Float)`
- Line 103: `buzzer_activated: Mapped[bool] = mapped_column(`
- Line 106: `occurred_at: Mapped[datetime] = mapped_column(`

### `mainmain.py`
- Line 28: `engine = create_engine(`
- Line 78: `__tablename__ = "teachers"`
- Line 80: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 81: `employee_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)`
- Line 82: `full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)`
- Line 83: `email: Mapped[str | None] = mapped_column(String(150), nullable=True)`
- Line 84: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 88: `__tablename__ = "attendance_events"`
- Line 90: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 91: `teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), index=True, nullable=False)`
- Line 92: `sensor_id: Mapped[str] = mapped_column(String(50), nullable=False)`
- Line 93: `event_type: Mapped[str] = mapped_column(String(10), nullable=False)`
- Line 94: `classroom: Mapped[str] = mapped_column(String(100), nullable=False)`
- Line 95: `occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 96: `received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 100: `__tablename__ = "noise_events"`
- Line 102: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 103: `sensor_id: Mapped[str] = mapped_column(String(50), nullable=False)`
- Line 104: `classroom: Mapped[str] = mapped_column(String(100), nullable=False)`
- Line 105: `noise_db: Mapped[float] = mapped_column(Float, nullable=False)`
- Line 106: `threshold_db: Mapped[float] = mapped_column(Float, nullable=False)`
- Line 107: `buzzer_activated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)`
- Line 108: `occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 112: `__tablename__ = "school_classes"`
- Line 117: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 118: `class_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)`
- Line 119: `academic_year: Mapped[str] = mapped_column(String(20), nullable=False)`
- Line 120: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 124: `__tablename__ = "subjects"`
- Line 126: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 127: `subject_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)`
- Line 128: `subject_code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)`
- Line 129: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 133: `__tablename__ = "students"`
- Line 135: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 136: `admission_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)`
- Line 137: `full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)`
- Line 138: `class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)`
- Line 139: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`
- Line 143: `__tablename__ = "teacher_assignments"`
- Line 148: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 149: `teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)`
- Line 150: `class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"), nullable=False, index=True)`
- Line 151: `subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False, index=True)`
- Line 152: `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)`

### `timetable_engine.py`
- Line 84: `__tablename__ = "sea_timetable_schedules"`
- Line 86: `id = Column(Integer, primary_key=True, index=True)`
- Line 87: `status = Column(String(30), nullable=False, default="DRAFT")`
- Line 88: `solver_status = Column(String(30), nullable=False)`
- Line 89: `academic_year = Column(String(30), nullable=True)`
- Line 90: `created_at = Column(DateTime, nullable=False, default=datetime.utcnow)`
- Line 91: `payload = Column(Text, nullable=False)`

### `auth/models.py`
- Line 20: `__tablename__ = "users"`
- Line 22: `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)`
- Line 24: `username: Mapped[str] = mapped_column(`
- Line 28: `email: Mapped[str] = mapped_column(`
- Line 32: `password_hash: Mapped[str] = mapped_column(`
- Line 36: `role: Mapped[str] = mapped_column(`
- Line 40: `status: Mapped[str] = mapped_column(`
- Line 44: `teacher_id: Mapped[int | None] = mapped_column(`
- Line 45: `ForeignKey("teachers.id"), nullable=True`
- Line 48: `student_id: Mapped[int | None] = mapped_column(`
- Line 49: `ForeignKey("students.id"), nullable=True`
- Line 52: `is_active: Mapped[bool] = mapped_column(`
- Line 56: `created_at: Mapped[datetime] = mapped_column(`

### `auth/sessions.py`
- Line 20: `__tablename__ = "login_sessions"`
- Line 22: `id: Mapped[int] = mapped_column(Integer, primary_key=True)`
- Line 24: `user_id: Mapped[int] = mapped_column(`
- Line 25: `ForeignKey("users.id"), nullable=False, index=True`
- Line 28: `token_id: Mapped[str] = mapped_column(`
- Line 32: `expires_at: Mapped[datetime] = mapped_column(`
- Line 36: `revoked: Mapped[bool] = mapped_column(`
- Line 40: `created_at: Mapped[datetime] = mapped_column(`


## 7. AUTHENTICATION AND ROLE SECURITY



### `academic_intelligence.py`
- 100: data["teacher_assignments"], "teacher_id"
- 103: data["qualifications"], "teacher_id"
- 110: (item.teacher_id, item.subject_id)
- 185: def academic_overview(db: Session = Depends(get_db)):
- 251: def academic_structure(db: Session = Depends(get_db)):
- 313: def curriculum_monitoring(db: Session = Depends(get_db)):
- 342: def teacher_workloads(db: Session = Depends(get_db)):
- 403: "teacher_id": teacher.id,
- 441: def academic_validation(db: Session = Depends(get_db)):
- 559: assignment.teacher_id
- 582: assignment.teacher_id,
- 589: teacher_id=teacher.id,
- 647: teacher_id=teacher.id,
- 668: teacher_id=teacher.id,

### `add_examination_management.py`
- 117: "from auth.routes import get_current_user, router as auth_router",
- 128: "hod",
- 129: "hod_academics",
- 131: "system_admin",
- 136: if user.role not in EXAM_MANAGEMENT_ROLES:
- 180: db: Session = Depends(get_db),
- 181: user: User = Depends(get_current_user),
- 249: db: Session = Depends(get_db),
- 250: user: User = Depends(get_current_user),

### `allocate_teachers.py`
- 36: q.teacher_id
- 49: workload[assignment.teacher_id] += 1
- 54: teacher_subjects[q.teacher_id].add(q.subject_id)
- 108: teacher_id = eligible[0]
- 111: "teacher_id": teacher_id,
- 114: "teacher": db.get(Teacher, teacher_id).full_name,
- 119: workload[teacher_id] += 1
- 159: teacher_id=p["teacher_id"],

### `apply_admin_dashboard.py`
- 13: backup = path.with_name(path.name + ".before-admin-dashboard")
- 25: if 'const isSystemAdmin = currentUser?.role === "system_admin";' not in app:
- 29: '  const isSystemAdmin = currentUser?.role === "system_admin";',
- 33: # Give the system administrator a distinct CSS scope.
- 37: '<div className={`sea-app ${isSystemAdmin ? "sea-admin-app" : ""}`}>',
- 45: if "admin-profile-card" not in app:
- 47: <div className="admin-profile-card">
- 48: <div className="admin-avatar" aria-hidden="true">
- 51: <div className="admin-profile-copy">
- 79: """{isSystemAdmin && page === "overview" ? "School administration overview." : "Your school's operations at a glance."}""",
- 83: # Add administrator-only User Management navigation.
- 105: # Page title for the new admin-only page.
- 116: # Create the administrator overview component.
- 117: admin_component = r'''
- 139: <div className="admin-overview">
- 140: <section className="admin-school-hero">
- 142: className="admin-school-hero-image"
- 146: <div className="admin-school-hero-shade" />
- 147: <div className="admin-school-hero-content">
- 148: <div className="admin-school-mark">
- 151: <div className="admin-school-hero-text">
- 152: <span className="admin-hero-eyebrow">SMART EDUCATION ARENA</span>
- 156: <div className="admin-hero-live">
- 166: <section className="admin-section">
- 167: <div className="admin-section-heading">
- 168: <span className="admin-section-dot" />
- 170: <span className="admin-section-rule" />
- 172: <div className="admin-stat-grid">
- 176: className={`admin-stat-card ${card.tone}`}
- 180: <div className="admin-stat-top">
- 185: <div className="admin-stat-footer">
- 193: <section className="admin-section">
- 194: <div className="admin-section-heading">
- 195: <span className="admin-section-dot" />
- 197: <span className="admin-section-rule" />
- 199: <article className="admin-shortcuts-panel">
- 200: <div className="admin-shortcuts-heading">
- 203: <p>Open an administration or school module</p>
- 205: <span className="admin-shortcut-count">{shortcuts.length} SHORTCUTS</span>
- 207: <div className="admin-shortcuts-grid">
- 213: className={`admin-shortcut admin-shortcut-${index % 7}`}
- 217: <span className="admin-shortcut-icon">
- 229: <section className="admin-section">
- 230: <div className="admin-section-heading">
- 231: <span className="admin-section-dot" />
- 233: <span className="admin-section-rule" />
- 235: <div className="admin-stat-grid">
- 239: className={`admin-stat-card ${card.tone}`}
- 243: <div className="admin-stat-top">
- 248: <div className="admin-stat-footer">
- 256: <div className="admin-system-footer">
- 260: System administrator workspace
- 268: const [roles, setRoles] = useState({});
- 274: const roleOptions = [
- 275: "principal", "deputy_principal", "hod", "teacher", "student",
- 276: "parent_guardian", "administrative_staff", "security_duty_officer"
- 299: const role = roles[user.id] || "teacher";
- 305: method: "POST",
- 308: body: JSON.stringify({ role })
- 312: setNotice(`${user.username} approved as ${role.replaceAll("_", " ")}.`);
- 322: <section className="admin-users-page">
- 323: <div className="admin-section-heading">
- 324: <span className="admin-section-dot" />
- 326: <span className="admin-section-rule" />
- 328: <article className="admin-shortcuts-panel">
- 329: <div className="admin-shortcuts-heading">
- 332: <p>Review new registrations and assign the correct role.</p>
- 341: <div className="admin-users-empty">Loading pending accounts...</div>
- 343: <div className="admin-users-empty">No pending registrations. You're all caught up.</div>
- 345: <div className="admin-users-list">
- 347: <div className="admin-user-row" key={user.id}>
- 348: <div className="admin-user-details">
- 355: value={roles[user.id] || "teacher"}
- 360: {roleOptions.map((role) => (
- 361: <option value={role} key={role}>{role.replaceAll("_", " ")}</option>
- 385: app = app.replace("export default function App()", admin_component + "export default function App()", 1)
- 387: # Add admin user-management page before the overview content.
- 388: admin_page_anchor = '        {/* OVERVIEW */}'
- 389: require(admin_page_anchor in app, "Overview render anchor not found.")
- 392: admin_page_anchor,
- 394: + admin_page_anchor,
- 398: # Keep the old overview for all other roles; use the new one only for system_admin.
- 423: # Close the non-admin wrapper at the end of the overview fragment.
- 439: # Add admin-only styling.
- 440: admin_css = r"""
- 443: .sea-admin-app {
- 444: --admin-navy: #202b3d;
- 447: .sea-admin-app .sea-session-bar {
- 454: .sea-admin-app .sea-session-bar small { color: #b9c5d5; }
- 455: .sea-admin-app .sea-session-bar button {
- 459: .sea-admin-app > .sidebar {
- 463: .sea-admin-app .school-brand { padding-bottom: 18px; border-bottom: 1px solid rgba(255,255,255,.12); }
- 464: .sea-admin-app .school-badge-frame { width: 74px; height: 82px; border-radius: 16px; }
- 465: .sea-admin-app .school-brand-name h2 { color: #fff; letter-spacing: .08em; }
- 466: .sea-admin-app .school-brand-name p,
- 467: .sea-admin-app .sea-brand-label,
- 468: .sea-admin-app .school-motto { color: #c6d0df; }
- 469: .sea-admin-app .admin-profile-card {
- 473: .sea-admin-app .admin-avatar {
- 478: .sea-admin-app .admin-profile-copy { display: flex; min-width: 0; flex-direction: column; gap: 3px; }

### `balanced_teacher_distribution.py`
- 66: load[a.teacher_id] += periods.get((a.class_id, a.subject_id), 0)
- 67: teacher_subjects[a.teacher_id].add(code)

### `class_curriculum.py`
- 51: def assign_track(class_id: int, track_id: int, db=Depends(get_db)):
- 128: db=Depends(get_db)
- 187: def class_curriculum(class_id: int, db=Depends(get_db)):

### `create_first_admin.py`
- 6: from auth.security import hash_password
- 11: if db.query(User).filter(User.role == "system_admin").first():
- 12: print("A system administrator already exists.")
- 17: password = getpass("Create password: ")
- 18: confirm = getpass("Confirm password: ")
- 23: if len(password) < 12:
- 26: if password != confirm:
- 36: admin = User(
- 39: password_hash=hash_password(password),
- 40: role="system_admin",
- 45: db.add(admin)
- 50: print("Role: system_admin")

### `integrate_sea_auth.py`
- 89: login_component = r'''
- 92: const [mode, setMode] = useState("login");
- 95: const [password, setPassword] = useState("");
- 108: const endpoint = mode === "login" ? "/auth/login" : "/auth/register";
- 110: const payload = mode === "login"
- 111: ? { username, password }
- 112: : { username, email, password };
- 115: method: "POST",
- 130: result.message || "Registration received. Await administrator approval."
- 132: setMode("login");
- 158: <h1>{mode === "login" ? "Welcome back." : "Create your account."}</h1>
- 160: {mode === "login"
- 196: <label htmlFor="sea-password">Password</label>
- 197: <div className="sea-password-wrap">
- 199: id="sea-password"
- 200: type={showPassword ? "text" : "password"}
- 201: value={password}
- 203: placeholder="Enter your password"
- 204: autoComplete={mode === "login" ? "current-password" : "new-password"}
- 210: className="sea-password-toggle"
- 220: : mode === "login"
- 230: setMode(mode === "login" ? "register" : "login");
- 235: {mode === "login"
- 254: login_component + "\nexport default function App() {",
- 284: // No active session. The login screen will be shown.
- 327: logout_handler = '''
- 330: await apiFetch("/auth/logout", { method: "POST" });
- 353: logout_handler + "  const highNoise = useMemo(",
- 382: <small>{String(currentUser.role || "").replaceAll("_", " ")}</small>
- 520: .sea-password-wrap {
- 526: .sea-password-toggle {
- 693: print("Login, registration, session check, cookie-aware API and logout added.")

### `main.py`
- 6: from fastapi.middleware.cors import CORSMiddleware
- 93: teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), index=True, nullable=False)
- 159: UniqueConstraint("teacher_id", "class_id", "subject_id", name="uq_teacher_class_subject"),
- 163: teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
- 216: "teacher_id", "subject_id",
- 222: teacher_id: Mapped[int] = mapped_column(
- 350: TeacherAssignment.teacher_id,
- 355: for _teacher_id, _subject_id in _existing_pairs:
- 358: TeacherSubjectQualification.teacher_id == _teacher_id,
- 365: teacher_id=_teacher_id,
- 412: teacher_id: int = Field(gt=0)
- 423: teacher_id: int
- 493: teacher_id: int = Field(gt=0)
- 500: teacher_id: int
- 513: teacher_id: int = Field(gt=0)
- 519: teacher_id: int
- 565: from auth.routes import get_current_user, router as auth_router
- 569: app.add_middleware(
- 570: CORSMiddleware,
- 576: allow_methods=["GET", "POST", "OPTIONS"],
- 610: def create_pathway(data: PathwayCreate, db: Session = Depends(get_db)):
- 637: def list_pathways(db: Session = Depends(get_db)):
- 649: db: Session = Depends(get_db),
- 689: def list_pathway_subjects(pathway_id: int, db: Session = Depends(get_db)):
- 722: def health(db: Session = Depends(get_db)):
- 733: def create_teacher(teacher: TeacherCreate, db: Session = Depends(get_db)):
- 753: def list_teachers(db: Session = Depends(get_db)):
- 762: def record_attendance(event: AttendanceCreate, db: Session = Depends(get_db)):
- 763: teacher = db.get(Teacher, event.teacher_id)
- 769: teacher_id=event.teacher_id,
- 783: def list_attendance(db: Session = Depends(get_db)):
- 792: def record_noise(event: NoiseCreate, db: Session = Depends(get_db)):
- 812: def list_noise_events(db: Session = Depends(get_db)):
- 821: def create_class(data: SchoolClassCreate, db: Session = Depends(get_db)):
- 844: def list_classes(db: Session = Depends(get_db)):
- 871: def create_subject(data: SubjectCreate, db: Session = Depends(get_db)):
- 893: def list_subjects(db: Session = Depends(get_db)):
- 898: def list_subjects(db: Session = Depends(get_db)):
- 923: def create_student(data: StudentCreate, db: Session = Depends(get_db)):
- 974: def list_students(db: Session = Depends(get_db)):
- 1004: def create_teacher_assignment(data: TeacherAssignmentCreate, db: Session = Depends(get_db)):
- 1005: teacher = db.get(Teacher, data.teacher_id)
- 1018: TeacherSubjectQualification.teacher_id == data.teacher_id,
- 1030: TeacherAssignment.teacher_id == data.teacher_id,
- 1039: teacher_id=data.teacher_id,
- 1049: teacher_id=teacher.id,
- 1060: def list_teacher_assignments(db: Session = Depends(get_db)):
- 1063: .join(Teacher, TeacherAssignment.teacher_id == Teacher.id)
- 1072: teacher_id=teacher.id,
- 1089: "hod",
- 1090: "hod_academics",
- 1092: "system_admin",
- 1097: if user.role not in EXAM_MANAGEMENT_ROLES:
- 1141: db: Session = Depends(get_db),
- 1142: user: User = Depends(get_current_user),
- 1210: db: Session = Depends(get_db),
- 1211: user: User = Depends(get_current_user),
- 1237: db: Session = Depends(get_db),
- 1239: teacher = db.get(Teacher, data.teacher_id)
- 1249: TeacherSubjectQualification.teacher_id == data.teacher_id,
- 1266: TeacherSubjectQualification.teacher_id == data.teacher_id
- 1301: teacher_id=data.teacher_id,
- 1312: teacher_id=teacher.id,
- 1322: "/teachers/{teacher_id}/qualifications",
- 1326: teacher_id: int,
- 1327: db: Session = Depends(get_db),
- 1329: teacher = db.get(Teacher, teacher_id)
- 1340: TeacherSubjectQualification.teacher_id == teacher_id
- 1348: teacher_id=teacher.id,
- 1387: db: Session = Depends(get_db),
- 1427: db: Session = Depends(get_db),
- 1445: db: Session = Depends(get_db),
- 1480: db: Session = Depends(get_db),
- 1519: db: Session = Depends(get_db),
- 1560: db: Session = Depends(get_db),
- 1599: db: Session = Depends(get_db),
- 1637: db: Session = Depends(get_db),
- 1700: db: Session = Depends(get_db),
- 1717: db: Session = Depends(get_db),
- 1759: def _get_linked_teacher(current_user, db):
- 1761: if str(current_user.role).lower() != "teacher":
- 1767: if not current_user.teacher_id:
- 1774: Teacher.id == current_user.teacher_id
- 1788: current_user: User = Depends(get_current_user),
- 1789: db: Session = Depends(get_db),
- 1791: teacher = _get_linked_teacher(current_user, db)
- 1803: current_user: User = Depends(get_current_user),
- 1804: db: Session = Depends(get_db),
- 1806: teacher = _get_linked_teacher(current_user, db)
- 1812: .filter(TeacherAssignment.teacher_id == teacher.id)
- 1820: "teacher_id": teacher.id,
- 1832: current_user: User = Depends(get_current_user),
- 1833: db: Session = Depends(get_db),
- 1835: teacher = _get_linked_teacher(current_user, db)
- 1840: .filter(TeacherAssignment.teacher_id == teacher.id)
- 1869: current_user: User = Depends(get_current_user),
- 1870: db: Session = Depends(get_db),
- 1872: teacher = _get_linked_teacher(current_user, db)
- 1876: .filter(AttendanceEvent.teacher_id == teacher.id)
- 1896: current_user: User = Depends(get_current_user),

### `main_backup.py`
- 6: from fastapi.middleware.cors import CORSMiddleware
- 81: teacher_id: Mapped[int] = mapped_column(
- 136: teacher_id: int
- 147: teacher_id: int
- 190: app.add_middleware(
- 191: CORSMiddleware,
- 197: allow_methods=["GET", "POST"],
- 223: db: Session = Depends(get_db),
- 246: def list_teachers(db: Session = Depends(get_db)):
- 263: db: Session = Depends(get_db),
- 265: teacher = db.get(Teacher, event.teacher_id)
- 293: def list_attendance(db: Session = Depends(get_db)):
- 312: db: Session = Depends(get_db),
- 337: def list_noise_events(db: Session = Depends(get_db)):

### `mainmain.py`
- 5: from fastapi.middleware.cors import CORSMiddleware
- 91: teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), index=True, nullable=False)
- 145: UniqueConstraint("teacher_id", "class_id", "subject_id", name="uq_teacher_class_subject"),
- 149: teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
- 180: teacher_id: int = Field(gt=0)
- 191: teacher_id: int
- 261: teacher_id: int = Field(gt=0)
- 268: teacher_id: int
- 287: app.add_middleware(
- 288: CORSMiddleware,
- 294: allow_methods=["GET", "POST", "OPTIONS"],
- 309: def health(db: Session = Depends(get_db)):
- 320: def create_teacher(teacher: TeacherCreate, db: Session = Depends(get_db)):
- 340: def list_teachers(db: Session = Depends(get_db)):
- 349: def record_attendance(event: AttendanceCreate, db: Session = Depends(get_db)):
- 350: teacher = db.get(Teacher, event.teacher_id)
- 356: teacher_id=event.teacher_id,
- 370: def list_attendance(db: Session = Depends(get_db)):
- 379: def record_noise(event: NoiseCreate, db: Session = Depends(get_db)):
- 399: def list_noise_events(db: Session = Depends(get_db)):
- 408: def create_class(data: SchoolClassCreate, db: Session = Depends(get_db)):
- 431: def list_classes(db: Session = Depends(get_db)):
- 442: def create_subject(data: SubjectCreate, db: Session = Depends(get_db)):
- 460: def list_subjects(db: Session = Depends(get_db)):
- 469: def create_student(data: StudentCreate, db: Session = Depends(get_db)):
- 500: def list_students(db: Session = Depends(get_db)):
- 530: def create_teacher_assignment(data: TeacherAssignmentCreate, db: Session = Depends(get_db)):
- 531: teacher = db.get(Teacher, data.teacher_id)
- 544: TeacherAssignment.teacher_id == data.teacher_id,
- 553: teacher_id=data.teacher_id,
- 563: teacher_id=teacher.id,
- 574: def list_teacher_assignments(db: Session = Depends(get_db)):
- 577: .join(Teacher, TeacherAssignment.teacher_id == Teacher.id)
- 586: teacher_id=teacher.id,

### `patch_sea.py`
- 51: def create_subject(data: SubjectCreate, db: Session = Depends(get_db)):
- 73: def list_subjects(db: Session = Depends(get_db)):
- 111: def create_student(data: StudentCreate, db: Session = Depends(get_db)):

### `sea_staffing_setup.py`
- 204: (q.teacher_id, q.subject_id)
- 268: for teacher_id, subject_id in missing_pairs:
- 271: teacher_id=teacher_id,
- 316: assignment.teacher_id
- 320: f"{assignment.teacher_id}, {subject.subject_code}"
- 325: teacher_load[assignment.teacher_id] += weekly_periods(
- 330: teacher_assignment_count[assignment.teacher_id] += 1
- 380: teacher_id=selected.id,

### `source_teachers.py`
- 33: t.id AS teacher_id,
- 39: JOIN teachers t ON t.id = q.teacher_id
- 65: JOIN teachers t ON t.id = a.teacher_id
- 95: len(set(q.teacher_id for q in qualifications)))

### `teacher_allocation_engine.py`
- 65: SELECT teacher_id, subject_id
- 70: SELECT teacher_id, class_id, subject_id
- 113: qualification_map[q["teacher_id"]].add(subject["code"])
- 123: for teacher_id, name in teacher_names.items():
- 124: codes = qualification_map[teacher_id]
- 127: invalid_teachers.add(teacher_id)
- 135: invalid_teachers.add(teacher_id)
- 245: teacher_id = assignment["teacher_id"]
- 253: if teacher_id not in teacher_names:
- 262: if code not in qualification_map[teacher_id]:
- 265: f"{teacher_names[teacher_id]} is not supported "
- 270: assigned_teacher[key].append(teacher_id)
- 271: teacher_load[teacher_id] += weekly_demand[key]
- 272: teacher_class_count[teacher_id] += 1
- 280: for key, teacher_ids in assigned_teacher.items():
- 281: if len(set(teacher_ids)) > 1:
- 325: for teacher_id, teacher_subject_codes in qualification_map.items():
- 327: if teacher_id in invalid_teachers:
- 333: if teacher_load[teacher_id] + periods > MAX_WEEKLY_PERIODS:
- 336: candidates.append(teacher_id)
- 353: "teacher_id": chosen_teacher,
- 376: f"{teacher_names[item['teacher_id']]:25} | "
- 388: for teacher_id, name in teacher_names.items():
- 389: load = teacher_load[teacher_id]
- 394: subjects = sorted(qualification_map[teacher_id])
- 448: (teacher_id, class_id, subject_id, created_at)
- 450: (:teacher_id, :class_id, :subject_id, CURRENT_TIMESTAMP)
- 453: "teacher_id": item["teacher_id"],

### `timetable_engine.py`
- 17: GET  /timetable/{timetable_id}/teacher/{teacher_id}/pdf
- 134: if assignment.teacher_id not in teacher_by_id:
- 139: if key in assignment_map and assignment_map[key] != assignment.teacher_id:
- 144: assignment_map[key] = assignment.teacher_id
- 191: teacher_id = assignment_map.get((school_class.id, subject_id))
- 192: if teacher_id is None:
- 201: "teacher_id": teacher_id,
- 202: "teacher_name": _teacher_name(teacher_by_id[teacher_id]),
- 264: teacher_subjects.setdefault(assignment.teacher_id, set()).add(
- 268: f"{_teacher_name(teacher_by_id[teacher_id])}: {sorted(codes)}"
- 269: for teacher_id, codes in teacher_subjects.items()
- 293: tid = subject["teacher_id"]
- 356: "teacher_id": subject["teacher_id"],
- 377: teacher_slot = (entry["teacher_id"], entry["day_index"], entry["period_index"])
- 632: db: Session = Depends(main.get_db),
- 693: "teachers_in_assignments": len({item["teacher_id"] for item in entries}),
- 713: def list_timetables(db: Session = Depends(main.get_db)):
- 729: def get_timetable(timetable_id: int, db: Session = Depends(main.get_db)):
- 748: db: Session = Depends(main.get_db),
- 772: @router.get("/{timetable_id}/teacher/{teacher_id}/pdf")
- 775: teacher_id: int,
- 776: db: Session = Depends(main.get_db),
- 782: entries = [item for item in payload["entries"] if item["teacher_id"] == teacher_id]
- 792: filename = f"SEA_Teacher_{teacher_id}_Timetable.pdf"

### `update_admin_visuals.py`
- 21: className="admin-school-hero-image"
- 25: <div className="admin-school-hero-shade" />
- 49: .sea-admin-app .admin-school-hero {
- 64: .sea-admin-app .admin-school-hero::before {
- 80: .sea-admin-app .admin-school-hero::after {
- 91: .sea-admin-app .admin-school-hero-content {
- 96: .sea-admin-app .admin-school-hero-text {
- 101: .sea-admin-app .admin-school-hero p {
- 106: .sea-admin-app .admin-school-mark {
- 118: .sea-admin-app .admin-shortcuts-panel {
- 137: .sea-admin-app .admin-shortcuts-heading {
- 145: .sea-admin-app .admin-shortcuts-grid {
- 154: .sea-admin-app .admin-shortcut {
- 166: .sea-admin-app .admin-shortcut:hover {
- 172: .sea-admin-app .admin-shortcut strong {
- 177: .sea-admin-app .admin-shortcut small {
- 182: .sea-admin-app .admin-school-hero {
- 186: .sea-admin-app .admin-shortcuts-panel {
- 190: .sea-admin-app .admin-shortcut {

### `auth/models.py`
- 32: password_hash: Mapped[str] = mapped_column(
- 36: role: Mapped[str] = mapped_column(
- 44: teacher_id: Mapped[int | None] = mapped_column(
- 48: student_id: Mapped[int | None] = mapped_column(

### `auth/routes.py`
- 13: hash_password,
- 14: verify_password,
- 28: password: str = Field(min_length=8, max_length=128)
- 33: password: str
- 37: role: str
- 42: current_password: str = Field(min_length=1, max_length=128)
- 43: new_password: str = Field(min_length=8, max_length=128)
- 51: "role": user.role,
- 54: "teacher_id": user.teacher_id,
- 55: "student_id": user.student_id,
- 59: def get_current_user(request: Request, db: Session = Depends(get_db)):
- 102: def require_management(user: User = Depends(get_current_user)):
- 103: if user.role not in ["system_admin", "principal"]:
- 109: def register(data: RegisterRequest, db: Session = Depends(get_db)):
- 121: password_hash=hash_password(data.password),
- 122: role="pending",
- 137: @router.post("/login")
- 138: def login(data: LoginRequest, request: Request, response: Response,
- 139: db: Session = Depends(get_db)):
- 153: User.teacher_id == teacher.id
- 173: detail="Teacher account setup needs administrator assistance.",
- 179: password_hash=hash_password(teacher.employee_code),
- 180: role="teacher",
- 182: teacher_id=teacher.id,
- 189: if not user or not verify_password(data.password, user.password_hash):
- 192: detail="Incorrect username or password",
- 201: # A teacher using their employee code as the password must change it.
- 202: if user.teacher_id:
- 204: Teacher.id == user.teacher_id
- 207: if teacher and data.password.casefold() == teacher.employee_code.casefold():
- 209: "message": "Your temporary password must be changed.",
- 210: "requires_password_change": True,
- 222: login_session = LoginSession(
- 229: db.add(login_session)
- 245: @router.post("/teacher/change-password")
- 246: def teacher_change_password(
- 248: db: Session = Depends(get_db),
- 254: User.teacher_id.isnot(None),
- 257: if not user or not verify_password(
- 258: data.current_password, user.password_hash
- 262: detail="Invalid teacher code or temporary password.",
- 266: Teacher.id == user.teacher_id
- 273: if data.current_password.casefold() != teacher.employee_code.casefold():
- 276: detail="The temporary password has already been replaced. Please sign in normally.",
- 279: password = data.new_password
- 282: len(password) >= 8
- 283: and any(char.isupper() for char in password)
- 284: and any(char.islower() for char in password)
- 285: and any(char.isdigit() for char in password)
- 286: and any(not char.isalnum() for char in password)
- 293: if password.casefold() == teacher.employee_code.casefold():
- 296: detail="Your new password must be different from your employee code.",
- 299: user.password_hash = hash_password(password)
- 303: "message": "Password updated successfully. Please sign in using your new password."
- 307: @router.post("/logout")
- 308: def logout(request: Request, response: Response, db: Session = Depends(get_db)):
- 330: def me(user: User = Depends(get_current_user)):
- 336: db: Session = Depends(get_db),
- 337: manager: User = Depends(require_management),
- 347: db: Session = Depends(get_db),
- 348: manager: User = Depends(require_management),
- 350: allowed_roles = {
- 351: "system_admin",
- 354: "hod",
- 358: "administrative_staff",
- 362: role = data.role.strip().lower()
- 364: if role not in allowed_roles:
- 365: raise HTTPException(status_code=400, detail="Invalid role")
- 367: if manager.role == "principal" and role in ["system_admin", "principal"]:
- 368: raise HTTPException(status_code=403, detail="Only the system administrator can assign this role")
- 375: user.role = role

### `auth/security.py`
- 9: password_hash = PasswordHash.recommended()
- 11: def hash_password(password: str) -> str:
- 12: return password_hash.hash(password)
- 14: def verify_password(password: str, hashed: str) -> bool:
- 15: return password_hash.verify(password, hashed)
- 18: secret = os.getenv("SEA_JWT_SECRET")
- 20: raise RuntimeError("SEA_JWT_SECRET is not configured")
- 33: secret = os.getenv("SEA_JWT_SECRET")
- 35: raise RuntimeError("SEA_JWT_SECRET is not configured")

### `auth/sessions.py`
- 20: __tablename__ = "login_sessions"

### `sea-frontend/src/App.before-auth-build.jsx`
- 122: const [assignmentForm, setAssignmentForm] = useState({ teacher_id: "", class_id: "", subject_id: "" });
- 403: method: "POST",
- 481: method: "POST",
- 536: teacher_id: Number(assignmentForm.teacher_id),
- 540: if (ok) setAssignmentForm({ teacher_id: "", class_id: "", subject_id: "" });
- 1104: <div className="alert error" role="alert">
- 1116: <div className="alert success" role="status">
- 1382: #{item.teacher_id ?? "—"}
- 1886: <td>#{item.teacher_id ?? "—"}</td>
- 3310: <select required value={assignmentForm.teacher_id}
- 3311: onChange={(e) => setAssignmentForm({ ...assignmentForm, teacher_id: e.target.value })}>

### `sea-frontend/src/App.before-auth-integration.jsx`
- 122: const [assignmentForm, setAssignmentForm] = useState({ teacher_id: "", class_id: "", subject_id: "" });
- 403: method: "POST",
- 481: method: "POST",
- 536: teacher_id: Number(assignmentForm.teacher_id),
- 540: if (ok) setAssignmentForm({ teacher_id: "", class_id: "", subject_id: "" });
- 1104: <div className="alert error" role="alert">
- 1116: <div className="alert success" role="status">
- 1382: #{item.teacher_id ?? "—"}
- 1886: <td>#{item.teacher_id ?? "—"}</td>
- 3310: <select required value={assignmentForm.teacher_id}
- 3311: onChange={(e) => setAssignmentForm({ ...assignmentForm, teacher_id: e.target.value })}>

### `sea-frontend/src/App.jsx`
- 124: const [mode, setMode] = useState("login");
- 127: const [password, setPassword] = useState("");
- 143: if (mustChangePassword && password !== confirmPassword) {
- 144: throw new Error("Your new passwords do not match.");
- 148: ? "/auth/teacher/change-password"
- 149: : mode === "login" ? "/auth/login" : "/auth/register";
- 154: current_password: temporaryPassword,
- 155: new_password: password,
- 157: : mode === "login"
- 158: ? { username, password }
- 159: : { username, email, password };
- 162: method: "POST",
- 181: result.message || "Password updated. Please sign in with your new password."
- 183: } else if (result.requires_password_change) {
- 184: setTemporaryPassword(password);
- 188: setMessage("First login detected. Create your personal password to continue.");
- 191: result.message || "Registration received. Await administrator approval."
- 193: setMode("login");
- 222: : mode === "login" ? "Welcome back." : "Create your account."}
- 226: ? "Choose a personal password before entering your teacher workspace."
- 227: : mode === "login"
- 263: <label htmlFor="sea-password">
- 264: {mustChangePassword ? "New personal password" : "Password"}
- 266: <div className="sea-password-wrap">
- 268: id="sea-password"
- 269: type={showPassword ? "text" : "password"}
- 270: value={password}
- 272: placeholder={mustChangePassword ? "Create a strong password" : "Enter your password"}
- 273: autoComplete={mustChangePassword ? "new-password" : mode === "login" ? "current-password" : "new-password"}
- 279: className="sea-password-toggle"
- 288: <label htmlFor="sea-confirm-password">Confirm new password</label>
- 290: id="sea-confirm-password"
- 291: type="password"
- 294: placeholder="Enter your new password again"
- 295: autoComplete="new-password"
- 309: ? "Save new password"
- 310: : mode === "login"
- 320: setMode(mode === "login" ? "register" : "login");
- 325: {mode === "login"
- 363: <div className="admin-overview">
- 364: <section className="admin-school-hero">
- 365: <div className="admin-school-hero-content">
- 366: <div className="admin-school-mark">
- 369: <div className="admin-school-hero-text">
- 370: <span className="admin-hero-eyebrow">SMART EDUCATION ARENA</span>
- 374: <div className="admin-hero-live">
- 384: <section className="admin-section">
- 385: <div className="admin-section-heading">
- 386: <span className="admin-section-dot" />
- 388: <span className="admin-section-rule" />
- 390: <div className="admin-stat-grid">
- 394: className={`admin-stat-card ${card.tone}`}
- 398: <div className="admin-stat-top">
- 403: <div className="admin-stat-footer">
- 411: <section className="admin-section">
- 412: <div className="admin-section-heading">
- 413: <span className="admin-section-dot" />
- 415: <span className="admin-section-rule" />
- 417: <article className="admin-shortcuts-panel">
- 418: <div className="admin-shortcuts-heading">
- 421: <p>Open an administration or school module</p>
- 423: <span className="admin-shortcut-count">{shortcuts.length} SHORTCUTS</span>
- 425: <div className="admin-shortcuts-grid">
- 431: className={`admin-shortcut admin-shortcut-${index % 7}`}
- 435: <span className="admin-shortcut-icon">
- 447: <section className="admin-section">
- 448: <div className="admin-section-heading">
- 449: <span className="admin-section-dot" />
- 451: <span className="admin-section-rule" />
- 453: <div className="admin-stat-grid">
- 457: className={`admin-stat-card ${card.tone}`}
- 461: <div className="admin-stat-top">
- 466: <div className="admin-stat-footer">
- 474: <div className="admin-system-footer">
- 478: System administrator workspace
- 486: const [roles, setRoles] = useState({});
- 492: const roleOptions = [
- 493: "principal", "deputy_principal", "hod", "teacher", "student",
- 494: "parent_guardian", "administrative_staff", "security_duty_officer"
- 523: const role = roles[user.id] || "teacher";
- 529: method: "POST",
- 532: body: JSON.stringify({ role })
- 536: setNotice(`${user.username} approved as ${role.replaceAll("_", " ")}.`);
- 546: <section className="admin-users-page">
- 547: <div className="admin-section-heading">
- 548: <span className="admin-section-dot" />
- 550: <span className="admin-section-rule" />
- 552: <article className="admin-shortcuts-panel">
- 553: <div className="admin-shortcuts-heading">
- 556: <p>Review new registrations and assign the correct role.</p>
- 565: <div className="admin-users-empty">Loading pending accounts...</div>
- 567: <div className="admin-users-empty">No pending registrations. You're all caught up.</div>
- 569: <div className="admin-users-list">
- 571: <div className="admin-user-row" key={user.id}>
- 572: <div className="admin-user-details">
- 579: value={roles[user.id] || "teacher"}
- 584: {roleOptions.map((role) => (
- 585: <option value={role} key={role}>{role.replaceAll("_", " ")}</option>
- 608: const isSystemAdmin = currentUser?.role === "system_admin";
- 628: const [assignmentForm, setAssignmentForm] = useState({ teacher_id: "", class_id: "", subject_id: "" });

### `sea-frontend/src/App.login-backup.jsx`
- 97: const [assignmentForm, setAssignmentForm] = useState({ teacher_id: "", class_id: "", subject_id: "" });
- 378: method: "POST",
- 456: method: "POST",
- 511: teacher_id: Number(assignmentForm.teacher_id),
- 515: if (ok) setAssignmentForm({ teacher_id: "", class_id: "", subject_id: "" });
- 1074: <div className="alert error" role="alert">
- 1086: <div className="alert success" role="status">
- 1352: #{item.teacher_id ?? "—"}
- 1856: <td>#{item.teacher_id ?? "—"}</td>
- 3280: <select required value={assignmentForm.teacher_id}
- 3281: onChange={(e) => setAssignmentForm({ ...assignmentForm, teacher_id: e.target.value })}>

### `sea-frontend/src/App.pre-redesign.jsx`
- 97: const [assignmentForm, setAssignmentForm] = useState({ teacher_id: "", class_id: "", subject_id: "" });
- 378: method: "POST",
- 456: method: "POST",
- 511: teacher_id: Number(assignmentForm.teacher_id),
- 515: if (ok) setAssignmentForm({ teacher_id: "", class_id: "", subject_id: "" });
- 1074: <div className="alert error" role="alert">
- 1086: <div className="alert success" role="status">
- 1352: #{item.teacher_id ?? "—"}
- 1856: <td>#{item.teacher_id ?? "—"}</td>
- 3280: <select required value={assignmentForm.teacher_id}
- 3281: onChange={(e) => setAssignmentForm({ ...assignmentForm, teacher_id: e.target.value })}>

### `sea-frontend/src/App_backup.jsx`
- 181: method: "POST",
- 494: <div className="alert error" role="alert">
- 500: <div className="alert success" role="status">
- 633: #{item.teacher_id ?? "—"}
- 885: <td>#{item.teacher_id ?? "—"}</td>

### `sea-frontend/src/components/TeacherDashboard.jsx`
- 35: const teacherId = currentUser?.teacher_id;
- 48: "Please ask the administrator to connect your teacher record."

### `sea-frontend/src/components/TimetableManagement.jsx`
- 52: .filter((entry) => entry.teacher_id != null)
- 54: String(entry.teacher_id),
- 56: id: entry.teacher_id,
- 86: if (entry.teacher_id != null) {
- 87: uniqueTeachers.set(String(entry.teacher_id), {
- 88: id: entry.teacher_id,
- 115: (entry) => String(entry.teacher_id) === selectedTeacher


## 8. EXISTING TESTS AND QUALITY CHECKS


- `sea-frontend` exists

### Backend syntax check
```text

```

### Frontend package scripts
```json
{
  "dev": "vite",
  "build": "vite build",
  "lint": "eslint .",
  "preview": "vite preview"
}
```


## 9. DEPLOYMENT AND ENVIRONMENT CONFIGURATION


Only environment variable NAMES are recorded; secret values are excluded.


## 10. DEPENDENCIES



### requirements.txt
```text

fastapi
uvicorn[standard]
sqlalchemy
reportlab>=4.0
ortools>=9.10

```

### sea-frontend/package.json
```text
{
  "name": "sea-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint .",
    "preview": "vite preview"
  },
  "dependencies": {
    "lucide-react": "^1.82.0",
    "react": "^19.2.8",
    "react-dom": "^19.2.8"
  },
  "devDependencies": {
    "@eslint/js": "^10.0.1",
    "@types/react": "^19.2.18",
    "@types/react-dom": "^19.2.7",
    "@vitejs/plugin-react": "^6.1.1",
    "eslint": "^10.10.0",
    "eslint-plugin-react-hooks": "^7.1.1",
    "eslint-plugin-react-refresh": "^0.5.6",
    "globals": "^17.12.0",
    "vite": "^8.3.0"
  }
}

```


## 11. KNOWN LIMITATIONS OF THIS AUTOMATED AUDIT



- Static analysis can identify declared routes and models but cannot prove
  that every route works at runtime.
- Database credentials and actual school records are intentionally excluded.
- Environment values and secrets are intentionally excluded.
- A listed feature is not necessarily complete or connected.
- Dynamic SQL, runtime-generated routes and external services may need
  separate investigation.
- The source snapshot should be used alongside this report.
