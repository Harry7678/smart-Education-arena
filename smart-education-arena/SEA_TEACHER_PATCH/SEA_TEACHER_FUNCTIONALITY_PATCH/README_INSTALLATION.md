# SEA Teacher Functionality Patch

## What this patch activates
- **Attendance:** take or update daily class attendance (Present, Absent, Late, Excused), with remarks. Records are saved by date and teacher.
- **Assessments:** create assessments for assigned class/subject combinations.
- **Marks:** enter and edit learner marks, with server-side checks against the assessment maximum.
- **Homework:** create and publish homework instructions and due dates for assigned classes and subjects.
- **Existing workspace:** preserves teacher profile, class/subject allocations, students, timetable, workload, and lesson plans.

All new endpoints use the authenticated teacher session and enforce the teacher's existing class/subject allocations. The patch adds new database tables only; it does not drop or rewrite existing tables.

## Install in GitHub Codespaces
1. Extract this ZIP.
2. Copy `apply_teacher_functionality_patch.py` and the entire `payload` folder into:
   `/workspaces/smart-Education-arena/smart-education-arena`
3. In the Codespaces terminal run:

```bash
cd /workspaces/smart-Education-arena/smart-education-arena
python apply_teacher_functionality_patch.py
```

4. Restart the backend:

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

5. In a second terminal restart the frontend:

```bash
cd /workspaces/smart-Education-arena/smart-education-arena/sea-frontend
npm run dev -- --host 0.0.0.0
```

## Test checklist
1. Sign in using a teacher account that is linked to a teacher profile.
2. Open **Take Attendance**, select an assigned class and date, mark learners, then save.
3. Refresh and reopen the same date; confirm saved attendance loads.
4. Open **Assessments**, create one for an assigned class and subject, enter marks, save, refresh, and confirm the marks remain.
5. Open **Homework**, create an item and confirm it appears in the saved list.
6. Test a teacher with no allocations; the system should show an empty state rather than exposing another teacher's records.

## Important scope
- This patch creates homework records and teacher-entered assessment marks. It does not implement student homework submission uploads, grading workflows beyond marks entry, messaging, push notifications, or AI integrations.
- Existing hardware attendance events remain separate from the new teacher-entered daily student attendance records.
- Assessment records created here are teacher workspace records; they are not automatically published to report cards or examination results.
- The installer creates a timestamped backup before changing files. To roll back, restore the three files from the printed backup folder.
- The frontend build and live database behavior must still be tested in your Codespace after installation. The patch has been checked for Python syntax against the supplied project source, but not run against your live school database.
