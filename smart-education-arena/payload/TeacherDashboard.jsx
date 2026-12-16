import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity, AlertCircle, ArrowRight, Bell, BookOpen, CalendarDays,
  ChartNoAxesCombined, CheckCircle2, ChevronDown, ClipboardCheck, Clock3,
  FileText, GraduationCap, LayoutDashboard, LifeBuoy, LogOut, Menu, MessageSquare,
  NotebookPen, Search, Settings, ShieldAlert, Sparkles, Users,
  UserRound, X, RefreshCw, CalendarCheck, BookMarked, ClipboardList,
} from "lucide-react";
import "./TeacherDashboard.css";

const API = "";

async function getJSON(path) {
  const response = await fetch(`${API}${path}`, { credentials: "include" });
  if (!response.ok) {
    let message = `${path} returned ${response.status}`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      // Keep the useful HTTP error when the server does not return JSON.
    }
    throw new Error(message);
  }
  return response.json();
}


async function postJSON(path, payload) {
  const response = await fetch(`${API}${path}`, {
    method: "POST", credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    let message = `${path} returned ${response.status}`;
    try { const body = await response.json(); message = body.detail || message; } catch {}
    throw new Error(message);
  }
  return response.json();
}

const NAV_ITEMS = [
  { label: "Dashboard", icon: LayoutDashboard, id: "dashboard" },
  { label: "My Classes", icon: Users, id: "classes" },
  { label: "My Subjects", icon: BookOpen, id: "subjects" },
  { label: "My Students", icon: GraduationCap, id: "students" },
  { label: "Attendance", icon: CalendarCheck, id: "attendance" },
  { label: "Lessons & Plans", icon: NotebookPen, id: "lessons" },
  { label: "Assessments", icon: ClipboardCheck, id: "assessments" },
  { label: "Homework", icon: FileText, id: "homework" },
  { label: "Performance", icon: ChartNoAxesCombined, id: "performance" },
  { label: "Timetable", icon: CalendarDays, id: "timetable" },
  { label: "Messages", icon: MessageSquare, id: "messages" },
  { label: "Notifications", icon: Bell, id: "notifications" },
  { label: "AI Assistant", icon: Sparkles, id: "ai" },
  { label: "Settings", icon: Settings, id: "settings" },
  { label: "My Workload", icon: ClipboardList, id: "workload" },
];

const DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
const dayToday = () => (new Date().getDay() + 6) % 7;
const fullDate = () => new Date().toLocaleDateString(undefined, {
  weekday: "long", year: "numeric", month: "long", day: "numeric",
});
const shortName = (name = "Teacher") => name.trim().split(/\s+/).slice(0, 2).map((part) => part[0]).join("").toUpperCase();
const safeArray = (value) => Array.isArray(value) ? value : [];

function EmptyState({ icon: Icon = AlertCircle, title, detail }) {
  return (
    <div className="sea-teacher-empty-state">
      <span className="sea-teacher-empty-icon"><Icon size={20} /></span>
      <strong>{title}</strong>
      <p>{detail}</p>
    </div>
  );
}

function PanelHeading({ icon: Icon, title, action, onAction }) {
  return (
    <div className="sea-teacher-panel-heading">
      <div className="sea-teacher-panel-title">
        {Icon && <span className="sea-teacher-panel-icon"><Icon size={19} /></span>}
        <h2>{title}</h2>
      </div>
      {action && (onAction ? <button type="button" className="sea-teacher-text-action" onClick={onAction}>{action}<ArrowRight size={14} /></button> : <span className="sea-teacher-filter-label">{action}<ChevronDown size={13} /></span>)}
    </div>
  );
}

function EmptyDonut({ color = "blue", label }) {
  return (
    <div className={`sea-teacher-donut sea-teacher-donut-${color} sea-teacher-donut-empty`} aria-label={label}>
      <div className="sea-teacher-donut-center"><strong>—</strong><span>Not available</span></div>
    </div>
  );
}



function TeacherOperations({ selected, assignments, students }) {
  const [classId, setClassId] = useState("");
  const [subjectId, setSubjectId] = useState("");
  const [title, setTitle] = useState("");
  const [instructions, setInstructions] = useState("");
  const [workDate, setWorkDate] = useState(new Date().toISOString().slice(0, 10));
  const [maxMarks, setMaxMarks] = useState("100");
  const [attendanceRows, setAttendanceRows] = useState([]);
  const [assessments, setAssessments] = useState([]);
  const [homework, setHomework] = useState([]);
  const [selectedAssessment, setSelectedAssessment] = useState("");
  const [marksRows, setMarksRows] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const classOptions = [...new Map(assignments.map(a => [String(a.class_id), { id: a.class_id, name: a.class_name }])).values()];
  const subjectOptions = assignments.filter(a => !classId || String(a.class_id) === String(classId));
  const classStudents = students.filter(s => String(s.class_id) === String(classId));

  useEffect(() => {
    if (!classId && classOptions.length) setClassId(String(classOptions[0].id));
  }, [classId, classOptions.length]);

  useEffect(() => {
    const first = subjectOptions[0];
    if (first && (!subjectId || !subjectOptions.some(a => String(a.subject_id) === String(subjectId)))) setSubjectId(String(first.subject_id));
  }, [classId, assignments.length]);

  const loadRows = useCallback(async () => {
    setError("");
    try {
      if (selected === "assessments") setAssessments(safeArray(await getJSON("/teacher/me/operations/assessments")));
      if (selected === "homework") setHomework(safeArray(await getJSON("/teacher/me/operations/homework")));
      if (selected === "attendance" && classId) {
        const data = await getJSON(`/teacher/me/operations/attendance?class_id=${encodeURIComponent(classId)}&attendance_date=${encodeURIComponent(workDate)}`);
        setAttendanceRows(safeArray(data));
      }
    } catch (err) { setError(err.message || "Could not load records."); }
  }, [selected, classId, workDate]);

  useEffect(() => { loadRows(); }, [loadRows]);

  useEffect(() => {
    if (!classStudents.length) { setAttendanceRows([]); return; }
    setAttendanceRows(current => classStudents.map(s => {
      const existing = current.find(r => String(r.student_id) === String(s.id));
      return existing || { student_id: s.id, student_name: s.full_name, admission_number: s.admission_number, status: "present", remarks: "" };
    }));
  }, [classId, students]);

  useEffect(() => {
    if (!selectedAssessment) { setMarksRows([]); return; }
    let active = true;
    getJSON(`/teacher/me/operations/assessments/${selectedAssessment}/marks`)
      .then(rows => { if (active) setMarksRows(safeArray(rows).map(r => ({...r, marks: r.marks == null ? "" : String(r.marks)}))); })
      .catch(err => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [selectedAssessment]);

  async function submitAttendance(e) {
    e.preventDefault(); setBusy(true); setError(""); setNotice("");
    try {
      const result = await postJSON("/teacher/me/operations/attendance", {
        class_id: Number(classId), attendance_date: workDate,
        records: attendanceRows.map(r => ({ student_id: Number(r.student_id), status: r.status, remarks: r.remarks || "" }))
      });
      setNotice(`Attendance saved for ${result.saved} learner(s).`);
      await loadRows();
    } catch (err) { setError(err.message || "Attendance could not be saved."); }
    finally { setBusy(false); }
  }

  async function createRecord(e) {
    e.preventDefault(); setBusy(true); setError(""); setNotice("");
    const isAssessment = selected === "assessments";
    try {
      const saved = await postJSON(`/teacher/me/operations/${isAssessment ? "assessments" : "homework"}`, {
        class_id: Number(classId), subject_id: Number(subjectId), title,
        ...(isAssessment ? { assessment_date: workDate, max_marks: Number(maxMarks) } : { due_date: workDate, instructions })
      });
      setTitle(""); setInstructions("");
      setNotice(`${isAssessment ? "Assessment" : "Homework"} created successfully.`);
      await loadRows();
      if (isAssessment) setSelectedAssessment(String(saved.id));
    } catch (err) { setError(err.message || "Could not save record."); }
    finally { setBusy(false); }
  }

  async function saveMarks(e) {
    e.preventDefault(); setBusy(true); setError(""); setNotice("");
    try {
      const records = marksRows.filter(r => String(r.marks).trim() !== "").map(r => ({
        student_id: Number(r.student_id), marks: Number(r.marks), remarks: r.remarks || ""
      }));
      const result = await postJSON(`/teacher/me/operations/assessments/${selectedAssessment}/marks`, { records });
      setNotice(`Saved marks for ${result.saved} learner(s).`);
      await loadRows();
    } catch (err) { setError(err.message || "Marks could not be saved."); }
    finally { setBusy(false); }
  }

  const assignedClassSubjectFields = <>
    <label>Class<select required value={classId} onChange={e => { setClassId(e.target.value); setSubjectId(""); }}><option value="">Choose class</option>{classOptions.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label>
    <label>Subject<select required value={subjectId} onChange={e => setSubjectId(e.target.value)}><option value="">Choose subject</option>{[...new Map(subjectOptions.map(a => [String(a.subject_id), a])).values()].map(a => <option key={a.subject_id} value={a.subject_id}>{a.subject_name}</option>)}</select></label>
  </>;

  return <section className="sea-teacher-workspace">
    <div className="sea-teacher-workspace-heading"><div><span className="sea-teacher-workspace-eyebrow">TEACHER OPERATIONS</span><h2>{selected === "attendance" ? "Class Attendance" : selected === "assessments" ? "Assessments & Marks" : "Homework Management"}</h2><p>Saved records are linked to your teacher account and assigned classes.</p></div></div>
    {error && <p className="sea-teacher-workspace-alert" role="alert">{error}</p>}
    {notice && <p className="sea-teacher-workspace-success" role="status">{notice}</p>}
    {!classOptions.length && <p className="sea-teacher-workspace-empty">No assigned classes are linked to this teacher account yet. Ask the administrator to allocate your class and subject.</p>}

    {selected === "attendance" && !!classOptions.length && <form className="sea-teacher-lesson-form" onSubmit={submitAttendance}>
      <h3>Take or update attendance</h3><div className="sea-teacher-lesson-form-row">{assignedClassSubjectFields}<label>Date<input type="date" required value={workDate} onChange={e => setWorkDate(e.target.value)}/></label></div>
      <div className="sea-teacher-workspace-table-wrap"><table className="sea-teacher-workspace-table"><thead><tr><th>Learner</th><th>Admission no.</th><th>Status</th><th>Remarks</th></tr></thead><tbody>
      {attendanceRows.map(r => <tr key={r.student_id}><td>{r.student_name || students.find(s => s.id === r.student_id)?.full_name}</td><td>{r.admission_number || students.find(s => s.id === r.student_id)?.admission_number || "—"}</td><td><select value={r.status} onChange={e => setAttendanceRows(rows => rows.map(x => x.student_id === r.student_id ? {...x,status:e.target.value} : x))}><option value="present">Present</option><option value="absent">Absent</option><option value="late">Late</option><option value="excused">Excused</option></select></td><td><input value={r.remarks || ""} onChange={e => setAttendanceRows(rows => rows.map(x => x.student_id === r.student_id ? {...x,remarks:e.target.value} : x))} placeholder="Optional"/></td></tr>)}
      </tbody></table>{!attendanceRows.length && <p className="sea-teacher-workspace-empty">No learners are linked to this class.</p>}</div>
      <button type="submit" disabled={busy || !attendanceRows.length}>{busy ? "Saving..." : "Save Attendance"}</button>
    </form>}

    {selected === "assessments" && !!classOptions.length && <>
      <form className="sea-teacher-lesson-form" onSubmit={createRecord}><h3>Create assessment</h3><div className="sea-teacher-lesson-form-row">{assignedClassSubjectFields}<label>Assessment date<input type="date" required value={workDate} onChange={e => setWorkDate(e.target.value)}/></label></div>
        <label>Assessment title<input required maxLength="180" value={title} onChange={e => setTitle(e.target.value)} placeholder="e.g. Mid-term Mathematics Test"/></label>
        <label>Maximum marks<input type="number" min="1" step="0.5" required value={maxMarks} onChange={e => setMaxMarks(e.target.value)}/></label>
        <button type="submit" disabled={busy || !assignments.length}>{busy ? "Creating..." : "Create Assessment"}</button>
      </form>
      <div className="sea-teacher-plan-list"><h3>My assessments</h3>{assessments.map(a => <article key={a.id}><strong>{a.title}</strong><span>{a.class_name} · {a.subject_name} · {a.assessment_date} · Max {a.max_marks} · {a.marked_count} marked</span><button type="button" onClick={() => setSelectedAssessment(String(a.id))}>Enter / edit marks</button></article>)}{!assessments.length && <p className="sea-teacher-workspace-empty">No assessments created yet.</p>}</div>
      {selectedAssessment && <form className="sea-teacher-lesson-form" onSubmit={saveMarks}><h3>Enter learner marks</h3><div className="sea-teacher-workspace-toolbar"><strong>{assessments.find(a => String(a.id) === selectedAssessment)?.title || "Selected assessment"}</strong><button type="button" onClick={() => setSelectedAssessment("")}>Close</button></div>
        <div className="sea-teacher-workspace-table-wrap"><table className="sea-teacher-workspace-table"><thead><tr><th>Learner</th><th>Admission no.</th><th>Marks</th><th>Remarks</th></tr></thead><tbody>{marksRows.map(r => <tr key={r.student_id}><td>{r.student_name}</td><td>{r.admission_number}</td><td><input type="number" min="0" max={assessments.find(a => String(a.id) === selectedAssessment)?.max_marks || 100} step="0.5" value={r.marks} onChange={e => setMarksRows(rows => rows.map(x => x.student_id === r.student_id ? {...x,marks:e.target.value} : x))}/></td><td><input value={r.remarks || ""} onChange={e => setMarksRows(rows => rows.map(x => x.student_id === r.student_id ? {...x,remarks:e.target.value} : x))}/></td></tr>)}</tbody></table></div>
        <button type="submit" disabled={busy}>{busy ? "Saving..." : "Save Marks"}</button></form>}
    </>}

    {selected === "homework" && !!classOptions.length && <>
      <form className="sea-teacher-lesson-form" onSubmit={createRecord}><h3>Create homework</h3><div className="sea-teacher-lesson-form-row">{assignedClassSubjectFields}<label>Due date<input type="date" required value={workDate} onChange={e => setWorkDate(e.target.value)}/></label></div>
        <label>Homework title<input required maxLength="180" value={title} onChange={e => setTitle(e.target.value)} placeholder="e.g. Algebra practice"/></label>
        <label>Instructions<textarea required rows="4" maxLength="5000" value={instructions} onChange={e => setInstructions(e.target.value)} placeholder="Write the task instructions and submission expectations."/></label>
        <button type="submit" disabled={busy}>{busy ? "Publishing..." : "Publish Homework"}</button>
      </form>
      <div className="sea-teacher-plan-list"><h3>Published homework</h3>{homework.map(h => <article key={h.id}><strong>{h.title}</strong><span>{h.class_name} · {h.subject_name} · Due {h.due_date}</span><p>{h.instructions}</p></article>)}{!homework.length && <p className="sea-teacher-workspace-empty">No homework has been created yet.</p>}</div>
    </>}
  </section>;
}


function TeacherWorkspace({ selected, assignments, students, timetable, onBack }) {
  const [query, setQuery] = useState("");
  const [classFilter, setClassFilter] = useState("all");
  const [plans, setPlans] = useState([]);
  const [loadingPlans, setLoadingPlans] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [form, setForm] = useState({
    title: "", class_id: "", subject_id: "", plan_date: new Date().toISOString().slice(0, 10),
    objectives: "", activities: "", resources: "",
  });
  const entries = safeArray(timetable?.entries);
  const classes = [...new Map(assignments.map(a => [String(a.class_id), { id: a.class_id, name: a.class_name }])).values()];
  const subjects = [...new Map(assignments.map(a => [String(a.subject_id), { id: a.subject_id, name: a.subject_name }])).values()];
  const assignedSubjects = [...new Map(assignments.filter(a => !form.class_id || String(a.class_id) === String(form.class_id)).map(a => [String(a.subject_id), a])).values()];
  const visibleStudents = students.filter(s =>
    `${s.full_name || ""} ${s.admission_number || ""}`.toLowerCase().includes(query.toLowerCase()) &&
    (classFilter === "all" || String(s.class_id) === classFilter)
  );
  const countStudents = id => students.filter(s => String(s.class_id) === String(id)).length;
  const weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];

  useEffect(() => {
    if (selected !== "lessons") return undefined;
    let live = true;
    setLoadingPlans(true);
    getJSON("/teacher/me/lesson-plans")
      .then(data => { if (live) setPlans(safeArray(data)); })
      .catch(err => { if (live) setError(err.message); })
      .finally(() => { if (live) setLoadingPlans(false); });
    return () => { live = false; };
  }, [selected]);

  async function savePlan(event) {
    event.preventDefault(); setError(""); setNotice("");
    if (!form.class_id || !form.subject_id) { setError("Choose one of your assigned classes and subjects."); return; }
    setSaving(true);
    try {
      const saved = await postJSON("/teacher/me/lesson-plans", {
        ...form, class_id: Number(form.class_id), subject_id: Number(form.subject_id),
      });
      setPlans(current => [saved, ...current]);
      setNotice("Lesson plan saved.");
      setForm(current => ({ ...current, title: "", objectives: "", activities: "", resources: "" }));
    } catch (err) { setError(err.message || "Could not save lesson plan."); }
    finally { setSaving(false); }
  }

  const headings = {
    classes: "My Classes", subjects: "My Subjects", students: "My Students",
    lessons: "Lessons & Plans", calendar: "My Calendar", timetable: "My Timetable", workload: "My Workload",
    performance: "Student Performance", assessments: "Assessments", homework: "Homework",
    messages: "Messages", notifications: "Notifications", ai: "SEA AI Assistant", settings: "Teacher Settings",
  };

  return <section className="sea-teacher-workspace">
    <div className="sea-teacher-workspace-heading">
      <div><span className="sea-teacher-workspace-eyebrow">TEACHER PORTAL</span>
        <h2>{headings[selected] || "Teacher Workspace"}</h2>
        <p>Records and actions connected to your authenticated teacher account.</p></div>
      <button type="button" className="sea-teacher-workspace-back" onClick={onBack}>Back to Dashboard <ArrowRight size={15}/></button>
    </div>
    {error && <p className="sea-teacher-workspace-alert" role="alert">{error}</p>}
    {notice && <p className="sea-teacher-workspace-success" role="status">{notice}</p>}

    {selected === "students" && <>
      <div className="sea-teacher-workspace-stats">
        <article><span>Assigned learners</span><strong>{students.length}</strong></article>
        <article><span>Assigned classes</span><strong>{classes.length}</strong></article>
      </div>
      <div className="sea-teacher-workspace-toolbar">
        <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search student or admission number"/>
        <select value={classFilter} onChange={e => setClassFilter(e.target.value)}>
          <option value="all">All assigned classes</option>
          {classes.map(c => <option key={c.id} value={String(c.id)}>{c.name}</option>)}
        </select>
      </div>
      <div className="sea-teacher-workspace-table-wrap"><table className="sea-teacher-workspace-table">
        <thead><tr><th>Student</th><th>Admission number</th><th>Class</th></tr></thead>
        <tbody>{visibleStudents.map(s => <tr key={s.id}><td><strong>{s.full_name}</strong></td><td>{s.admission_number || "Not recorded"}</td>
          <td>{classes.find(c => String(c.id) === String(s.class_id))?.name || "Class not linked"}</td></tr>)}</tbody>
      </table>{!visibleStudents.length && <p className="sea-teacher-workspace-empty">No matching students.</p>}</div>
    </>}

    {selected === "classes" && <div className="sea-teacher-workspace-card-grid">
      {classes.map(c => {
        const classAssignments = assignments.filter(a => String(a.class_id) === String(c.id));
        const classSubjects = [...new Set(classAssignments.map(a => a.subject_name))];
        const classEntries = entries.filter(e => String(e.class_id) === String(c.id));
        return <article className="sea-teacher-workspace-card" key={c.id}>
          <span className="sea-teacher-workspace-card-icon"><Users size={20}/></span><h3>{c.name}</h3>
          <p>{countStudents(c.id)} linked learner(s)</p><strong>{classSubjects.length} assigned subject(s)</strong>
          <ul>{classSubjects.map(s => <li key={s}>{s}</li>)}</ul>
          <small>{timetable?.published ? `${classEntries.length} published timetable entries/week` : "Timetable not published"}</small>
        </article>;
      })}
      {!classes.length && <p className="sea-teacher-workspace-empty">No classes allocated to your account.</p>}
    </div>}

    {selected === "subjects" && <div className="sea-teacher-workspace-table-wrap"><table className="sea-teacher-workspace-table">
      <thead><tr><th>Subject</th><th>Assigned class</th><th>Timetable entries/week</th></tr></thead>
      <tbody>{assignments.map(a => <tr key={a.id}><td><strong>{a.subject_name}</strong></td><td>{a.class_name}</td>
        <td>{timetable?.published ? entries.filter(e => String(e.class_id) === String(a.class_id) && String(e.subject_id) === String(a.subject_id)).length : "Not published"}</td></tr>)}</tbody>
    </table>{!assignments.length && <p className="sea-teacher-workspace-empty">No subject allocations.</p>}</div>}

    {selected === "workload" && <>
      <div className="sea-teacher-workspace-stats">
        <article><span>Assigned classes</span><strong>{classes.length}</strong></article>
        <article><span>Unique subjects</span><strong>{subjects.length}</strong></article>
        <article><span>Linked learners</span><strong>{students.length}</strong></article>
        <article><span>Published timetable entries/week</span><strong>{timetable?.published ? entries.length : "—"}</strong></article>
      </div>
      <p className="sea-teacher-workspace-note">Workload is calculated from actual allocations and the latest published timetable. Entries are not presented as teaching hours.</p>
      {!timetable?.published && <p className="sea-teacher-workspace-empty">No published timetable is available to calculate scheduled entries.</p>}
      <div className="sea-teacher-workspace-table-wrap"><table className="sea-teacher-workspace-table">
        <thead><tr><th>Class</th><th>Subject</th><th>Scheduled entries/week</th></tr></thead>
        <tbody>{assignments.map(a => <tr key={a.id}><td>{a.class_name}</td><td>{a.subject_name}</td>
          <td>{timetable?.published ? entries.filter(e => String(e.class_id) === String(a.class_id) && String(e.subject_id) === String(a.subject_id)).length : "Not published"}</td></tr>)}</tbody>
      </table></div>
    </>}

    {(selected === "calendar" || selected === "timetable") && <>
      {!timetable?.published && <p className="sea-teacher-workspace-empty">No published timetable is available.</p>}
      {weekdays.map((day, index) => {
        const dayEntries = entries.filter(e => Number(e.day_index) === index).sort((a,b) => Number(a.period_index)-Number(b.period_index));
        return <article className="sea-teacher-workspace-day" key={day}><h3>{day}</h3>
          {dayEntries.length ? dayEntries.map((e,i) => <div className="sea-teacher-workspace-event" key={`${day}-${e.period_index}-${i}`}>
            <strong>{e.subject_name || "Lesson"} · {e.class_name || "Class"}</strong><span>{e.start || "Time not set"} – {e.end || "Time not set"}</span>
          </div>) : <p>No scheduled lessons.</p>}</article>;
      })}
    </>}

    {selected === "lessons" && <>
      <form className="sea-teacher-lesson-form" onSubmit={savePlan}>
        <h3>Create a lesson plan</h3>
        <label>Lesson title<input required maxLength="180" value={form.title} onChange={e => setForm({...form,title:e.target.value})} placeholder="e.g. Introduction to fractions"/></label>
        <div className="sea-teacher-lesson-form-row">
          <label>Assigned class<select required value={form.class_id} onChange={e => {
            const id=e.target.value; const first=assignments.find(a=>String(a.class_id)===id);
            setForm({...form,class_id:id,subject_id:first?String(first.subject_id):""});
          }}><option value="">Choose class</option>{classes.map(c=><option key={c.id} value={c.id}>{c.name}</option>)}</select></label>
          <label>Assigned subject<select required value={form.subject_id} onChange={e=>setForm({...form,subject_id:e.target.value})}><option value="">Choose subject</option>
            {[...new Map(assignedSubjects.map(a=>[String(a.subject_id),a])).values()].map(a=><option key={a.subject_id} value={a.subject_id}>{a.subject_name}</option>)}</select></label>
          <label>Lesson date<input required type="date" value={form.plan_date} onChange={e=>setForm({...form,plan_date:e.target.value})}/></label>
        </div>
        <label>Learning objectives<textarea required maxLength="5000" rows="3" value={form.objectives} onChange={e=>setForm({...form,objectives:e.target.value})} placeholder="What should learners know or do?"/></label>
        <label>Teaching activities<textarea required maxLength="5000" rows="3" value={form.activities} onChange={e=>setForm({...form,activities:e.target.value})} placeholder="Introduction, development and conclusion."/></label>
        <label>Learning resources<textarea maxLength="5000" rows="2" value={form.resources} onChange={e=>setForm({...form,resources:e.target.value})} placeholder="Books, materials or equipment (optional)"/></label>
        <button type="submit" disabled={saving || !assignments.length}>{saving ? "Saving..." : "Save Lesson Plan"}</button>
      </form>
      <div className="sea-teacher-workspace-plan-list"><h3>Saved lesson plans</h3>
        {loadingPlans ? <p>Loading...</p> : plans.map(p=><article key={p.id}><strong>{p.title}</strong>
          <span>{p.class_name} · {p.subject_name} · {p.plan_date}</span><p><b>Objectives:</b> {p.objectives}</p>
          <p><b>Activities:</b> {p.activities}</p>{p.resources && <p><b>Resources:</b> {p.resources}</p>}</article>)}
        {!loadingPlans && !plans.length && <p className="sea-teacher-workspace-empty">No saved lesson plans yet.</p>}
      </div>
    </>}

    {["attendance","assessments","homework"].includes(selected) &&
      <TeacherOperations selected={selected} assignments={assignments} students={students} />}

    {!["students","classes","subjects","workload","calendar","timetable","lessons","attendance","assessments","homework"].includes(selected) &&
      <div className="sea-teacher-workspace-unavailable"><ShieldAlert size={28}/><h3>This workflow is not connected yet</h3>
        <p>SEA does not currently expose a teacher-scoped service for this section. Assessment marks, homework figures, messages and AI risk scores are not fabricated.</p></div>}
  </section>;
}

export default function TeacherDashboard({ currentUser, onLogout }) {
  const [teacher, setTeacher] = useState(null);
  const [assignments, setAssignments] = useState([]);
  const [students, setStudents] = useState([]);
  const [timetable, setTimetable] = useState(null);
  const [attendance, setAttendance] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [navActive, setNavActive] = useState("dashboard");
  const [navMessage, setNavMessage] = useState("");
  const [search, setSearch] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [term, setTerm] = useState("term-unspecified");
  const [quickAction, setQuickAction] = useState("");

  const teacherId = currentUser?.teacher_id;

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError("");
    if (!teacherId) {
      setTeacher(null);
      setAssignments([]);
      setStudents([]);
      setTimetable(null);
      setAttendance([]);
      setError("Your account is not linked to a teacher profile. Please ask the administrator to connect your teacher record.");
      setLoading(false);
      return;
    }

    const paths = [
      ["profile", "/teacher/me"],
      ["assignments", "/teacher/me/assignments"],
      ["students", "/teacher/me/students"],
      ["timetable", "/teacher/me/timetable"],
      ["attendance", "/teacher/me/attendance"],
    ];
    const results = await Promise.allSettled(paths.map(([, path]) => getJSON(path)));
    const data = Object.fromEntries(paths.map(([key], index) => [key, results[index]]));
    const profile = data.profile;
    if (profile.status === "fulfilled") setTeacher(profile.value);
    else setTeacher(null);
    setAssignments(data.assignments.status === "fulfilled" ? safeArray(data.assignments.value) : []);
    setStudents(data.students.status === "fulfilled" ? safeArray(data.students.value) : []);
    setTimetable(data.timetable.status === "fulfilled" ? data.timetable.value : null);
    setAttendance(data.attendance.status === "fulfilled" ? safeArray(data.attendance.value) : []);
    const unavailable = paths.filter((entry, index) => results[index].status === "rejected").map(([key]) => key);
    if (profile.status === "rejected") setError(profile.reason?.message || "Teacher profile could not be loaded.");
    else if (unavailable.length) setError(`Some dashboard data could not be loaded (${unavailable.join(", ")}). Refresh to try again.`);
    setLoading(false);
  }, [teacherId]);

  useEffect(() => { loadDashboard(); }, [loadDashboard]);

  const teacherName = teacher?.full_name || currentUser?.username || "Teacher";
  const classCount = new Set(assignments.map((item) => item.class_id).filter((value) => value != null)).size;
  const subjectCount = new Set(assignments.map((item) => item.subject_id).filter((value) => value != null)).size;
  const weeklyPeriods = safeArray(timetable?.entries).length;
  const academicYear = timetable?.academic_year || "Academic year not published";

  const sortedEntries = useMemo(() => safeArray(timetable?.entries).slice().sort((a, b) =>
    Number(a.day_index ?? 0) - Number(b.day_index ?? 0) || Number(a.period_index ?? 0) - Number(b.period_index ?? 0)
  ), [timetable]);

  const todayEntries = useMemo(() => {
    const weekday = dayToday();
    if (weekday > 4) return [];
    return sortedEntries.filter((entry) => Number(entry.day_index) === weekday);
  }, [sortedEntries]);

  const classRows = useMemo(() => {
    const grouped = new Map();
    assignments.forEach((item) => {
      const key = item.class_id ?? item.class_name;
      if (!grouped.has(key)) grouped.set(key, { id: key, name: item.class_name || "Class", subjects: new Set() });
      grouped.get(key).subjects.add(item.subject_name || "Subject");
    });
    return [...grouped.values()].map((item) => ({ ...item, subjectCount: item.subjects.size }));
  }, [assignments]);

  const searchResults = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return [];
    return [
      ...classRows.map((item) => ({ label: item.name, type: "Class", detail: `${item.subjectCount} assigned subject(s)` })),
      ...assignments.map((item) => ({ label: item.subject_name || "Subject", type: "Subject", detail: item.class_name || "Assigned class" })),
      ...students.map((item) => ({ label: item.full_name, type: "Student", detail: item.admission_number || "Student record" })),
    ].filter((item) => `${item.label} ${item.type} ${item.detail}`.toLowerCase().includes(query)).slice(0, 7);
  }, [search, classRows, assignments, students]);

  const handleNav = (item) => {
    setNavActive(item.id);
    setMobileNavOpen(false);
    setNavMessage("");
    setQuickAction("");
  };

  const handleQuickAction = (label) => {
    const target = {
      "Plan Lesson": "lessons", "AI Lesson Planner": "lessons",
      "Create Assignment": "homework", "Take Attendance": "attendance",
      "Enter Marks": "assessments", "SEA AI Assistant": "ai",
    }[label];
    const item = NAV_ITEMS.find(entry => entry.id === target);
    if (item) handleNav(item);
  };

  const displayTime = (value) => value || "Time not set";
  const dateLabel = fullDate();

  return (
    <div className="sea-teacher-dashboard">
      <aside className={`sea-teacher-sidebar ${mobileNavOpen ? "is-open" : ""}`}>
        <div className="sea-teacher-brand">
          <div className="sea-teacher-brand-mark"><GraduationCap size={39} strokeWidth={2.4} /><BookOpen size={24} /></div>
          <strong>SEA</strong>
          <span>Smart Education<br />Arena</span>
        </div>
        <nav className="sea-teacher-nav" aria-label="Teacher dashboard navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <button key={item.id} type="button" className={navActive === item.id ? "active" : ""} onClick={() => handleNav(item)}>
                <Icon size={19} strokeWidth={2.3} /><span>{item.label}</span>
                {item.id === "messages" && <i className="sea-teacher-nav-dot">•</i>}
              </button>
            );
          })}
        </nav>
        <div className="sea-teacher-sidebar-footer">
          <span className="sea-teacher-footer-star">★</span>
          <div><strong>Empowering Educators.</strong><span>Inspiring Learners.</span></div>
        </div>
      </aside>

      <header className="sea-teacher-topbar">
        <button className="sea-teacher-mobile-menu" type="button" onClick={() => setMobileNavOpen((value) => !value)} aria-label="Toggle navigation"><Menu size={21} /></button>
        <div className="sea-teacher-search-wrap">
          <Search size={20} />
          <input value={search} onChange={(event) => { setSearch(event.target.value); setSearchOpen(Boolean(event.target.value)); }} onFocus={() => setSearchOpen(Boolean(search))} placeholder="Search anything in SEA..." aria-label="Search SEA" />
          {search && <button type="button" className="sea-teacher-search-clear" onClick={() => { setSearch(""); setSearchOpen(false); }} aria-label="Clear search"><X size={16} /></button>}
          {searchOpen && search && <div className="sea-teacher-search-results">
            {searchResults.length ? searchResults.map((result, index) => <div key={`${result.type}-${index}`}><strong>{result.label}</strong><span>{result.type} · {result.detail}</span></div>) : <p>No matching classes, subjects or students.</p>}
          </div>}
        </div>
        <div className="sea-teacher-topbar-actions">
          <div className="sea-teacher-popover-anchor">
            <button type="button" className={`sea-teacher-icon-button ${notificationsOpen ? "is-active" : ""}`} onClick={() => { setNotificationsOpen((value) => !value); setProfileOpen(false); }} aria-label="Notifications"><Bell size={22} /><span className="sea-teacher-bell-dot" /></button>
            {notificationsOpen && <div className="sea-teacher-popover"><strong>Notifications</strong><p>SEA has not connected a teacher notification feed to this dashboard yet.</p><small>New notices will appear here when available.</small></div>}
          </div>
          <div className="sea-teacher-profile-menu">
            <button type="button" className="sea-teacher-profile-trigger" onClick={() => { setProfileOpen((value) => !value); setNotificationsOpen(false); }}>
              <span className="sea-teacher-avatar-photo">{shortName(teacherName)}</span>
              <span className="sea-teacher-profile-trigger-text"><strong>{teacherName}</strong><small>Teacher</small></span><ChevronDown size={14} />
            </button>
            {profileOpen && <div className="sea-teacher-popover sea-teacher-profile-popover"><strong>{teacherName}</strong><p>{teacher?.employee_code || "Staff code not linked"}</p><button type="button" onClick={() => setProfileOpen(false)}><UserRound size={15} /> Teacher profile</button>{onLogout && <button type="button" onClick={onLogout}><LogOut size={15} /> Sign out</button>}</div>}
          </div>
        </div>
      </header>

      <main className="sea-teacher-main">
        {error && <div className="sea-teacher-load-alert"><AlertCircle size={17} /><span>{error}</span><button type="button" onClick={loadDashboard}><RefreshCw size={15} /> Retry</button></div>}
        {navMessage && <div className="sea-teacher-notice"><AlertCircle size={17} /><span>{navMessage}</span><button type="button" onClick={() => setNavMessage("")} aria-label="Dismiss notice"><X size={16} /></button></div>}

        <section className="sea-teacher-welcome-banner">
          <div className="sea-teacher-welcome-copy">
            <h1>Welcome back, {teacherName}! <span aria-hidden="true">👋</span></h1>
            <p>Teach. Inspire. Transform.</p>
            <blockquote>“Education is the key to a brighter future.”</blockquote>
          </div>
          <div className="sea-teacher-year-card">
            <CalendarDays size={37} />
            <div><span>SEA Academic Year</span><strong>{academicYear}</strong><select aria-label="Academic term" value={term} onChange={(event) => setTerm(event.target.value)}><option value="term-unspecified">Term not specified</option><option value="1">Term 1</option><option value="2">Term 2</option><option value="3">Term 3</option></select></div>
          </div>
        </section>

        {navActive === "dashboard" ? (
          <>
        <section className="sea-teacher-kpi-grid" aria-label="Teacher summary">
          <article className="sea-teacher-kpi kpi-students"><span className="sea-teacher-kpi-icon"><Users size={35} /></span><div><span>My Students</span><strong>{loading ? "—" : students.length}</strong><small>Linked learners</small></div><button type="button" onClick={() => handleNav(NAV_ITEMS[3])}>View Details <ArrowRight size={14} /></button></article>
          <article className="sea-teacher-kpi kpi-classes"><span className="sea-teacher-kpi-icon"><BookOpen size={35} /></span><div><span>My Classes</span><strong>{loading ? "—" : classCount}</strong><small>Assigned classes</small></div><button type="button" onClick={() => handleNav(NAV_ITEMS[1])}>View Classes <ArrowRight size={14} /></button></article>
          <article className="sea-teacher-kpi kpi-subjects"><span className="sea-teacher-kpi-icon"><BookMarked size={35} /></span><div><span>My Subjects</span><strong>{loading ? "—" : subjectCount}</strong><small>Assigned subjects</small></div><button type="button" onClick={() => handleNav(NAV_ITEMS[2])}>View Subjects <ArrowRight size={14} /></button></article>
          <article className="sea-teacher-kpi kpi-workload"><span className="sea-teacher-kpi-icon"><ClipboardList size={35} /></span><div><span>My Workload</span><strong>{loading ? "—" : weeklyPeriods}</strong><small>Scheduled weekly periods</small></div><button type="button" onClick={() => handleNav(NAV_ITEMS.find(item => item.id === "workload"))}>Manage <ArrowRight size={14} /></button></article>
        </section>

        <section className="sea-teacher-analytics-grid">
          <article className="sea-teacher-panel sea-teacher-chart-panel">
            <PanelHeading icon={ChartNoAxesCombined} title="Student Performance" action="This Term" />
            <div className="sea-teacher-chart-content"><EmptyDonut color="blue" label="Student performance unavailable" /><div className="sea-teacher-chart-legend"><span><i className="legend-blue" />Assessment results</span><strong>Not connected</strong><span><i className="legend-orange" />Grade distribution</span><strong>Not available</strong><p>Connect teacher assessment results to display class performance.</p></div></div>
          </article>
          <article className="sea-teacher-panel sea-teacher-chart-panel">
            <PanelHeading icon={ChartNoAxesCombined} title="Homework Submission Rate" action="This Month" />
            <div className="sea-teacher-chart-content"><EmptyDonut color="purple" label="Homework submission rate unavailable" /><div className="sea-teacher-chart-legend"><span><i className="legend-purple" />Submitted</span><strong>—</strong><span><i className="legend-orange" />Pending</span><strong>—</strong><span><i className="legend-red" />Late</span><strong>—</strong><p>Assignment submission records are not available in the teacher API yet.</p></div></div>
          </article>
          <article className="sea-teacher-panel sea-teacher-trend-panel">
            <PanelHeading icon={ChartNoAxesCombined} title="Teacher Workload Trend" action="Last 4 Weeks" />
            <div className="sea-teacher-trend-chart"><div className="sea-teacher-trend-y"><span>100%</span><span>75%</span><span>50%</span><span>25%</span><span>0%</span></div><svg viewBox="0 0 360 160" role="img" aria-label="Workload trend awaiting historical data"><g className="sea-teacher-chart-grid"><path d="M18 12H348 M18 47H348 M18 82H348 M18 117H348 M18 152H348"/><path d="M18 12V152 M128 12V152 M238 12V152 M348 12V152"/></g><text x="18" y="158">W1</text><text x="128" y="158">W2</text><text x="238" y="158">W3</text><text x="348" y="158">W4</text></svg><div className="sea-teacher-trend-empty">Historical workload data not available</div></div>
          </article>
        </section>

        <section className="sea-teacher-lower-grid">
          <article className="sea-teacher-panel sea-teacher-schedule-panel">
            <PanelHeading icon={CalendarDays} title="Today's Schedule" action="View Full Calendar" onAction={() => handleNav(NAV_ITEMS.find(item => item.id === "timetable"))} />
            <div className="sea-teacher-date-line">{dateLabel}</div>
            {loading ? <EmptyState icon={Clock3} title="Loading timetable" detail="Retrieving your published schedule." /> : todayEntries.length ? <div className="sea-teacher-schedule-list">{todayEntries.map((entry, index) => <div className="sea-teacher-schedule-row" key={`${entry.day_index}-${entry.period_index}-${index}`}><i className={`schedule-dot dot-${index % 5}`} /><span className="sea-teacher-schedule-time">{displayTime(entry.start)} – {displayTime(entry.end)}</span><i className={`schedule-dot dot-${(index + 1) % 5}`} /><strong>{entry.subject_name || "Lesson"} – {entry.class_name || "Class"}</strong></div>)}</div> : <EmptyState icon={CalendarCheck} title="No lessons scheduled today" detail={timetable?.published ? "There are no entries for today's weekday in your published timetable." : "A published timetable will appear here when available."} />}
          </article>
          <article className="sea-teacher-panel sea-teacher-ai-planner-panel">
            <PanelHeading icon={Sparkles} title="AI Lesson Planner" />
            <div className="sea-teacher-ai-planner-content"><div><p>Generate engaging lesson plans, activities and quizzes with the power of AI.</p><button type="button" className="sea-teacher-ai-button" onClick={() => handleQuickAction("AI Lesson Planner")}><Sparkles size={16} /> Generate Lesson Plan <ArrowRight size={15} /></button><small>AI service connection required</small></div><div className="sea-teacher-ai-illustration"><Sparkles size={28} /><BookOpen size={47} /></div></div>
          </article>
          <article className="sea-teacher-panel sea-teacher-risk-panel">
            <PanelHeading icon={ShieldAlert} title="AI Student Risk Alerts" action="View All" onAction={() => handleNav(NAV_ITEMS[7])} />
            <EmptyState icon={Activity} title="Risk insights not connected" detail="SEA does not currently provide a teacher-scoped risk-alert feed. No learner risk labels are being invented." />
          </article>
        </section>

        <section className="sea-teacher-bottom-grid">
          <article className="sea-teacher-panel"><PanelHeading icon={Users} title="My Teaching Allocation" action="View Classes" onAction={() => handleNav(NAV_ITEMS[1])} />{classRows.length ? <div className="sea-teacher-allocation-list">{classRows.slice(0, 5).map((item) => <div key={item.id}><strong>{item.name}</strong><span>{item.subjectCount} subject(s)</span></div>)}</div> : <EmptyState icon={BookOpen} title="No class allocations" detail="Your assigned classes will appear here." />}</article>
          <article className="sea-teacher-panel"><PanelHeading icon={Activity} title="Recent Activity" /><div className="sea-teacher-recent-list">{attendance.slice(0, 4).map((item) => <div key={item.id}><span className="sea-teacher-recent-icon"><CheckCircle2 size={16} /></span><div><strong>{item.event_type || "Attendance event"}</strong><small>{item.classroom || "Teacher attendance"}</small></div><time>{item.occurred_at ? new Date(item.occurred_at).toLocaleDateString() : "Recorded"}</time></div>)}{!attendance.length && <EmptyState icon={Activity} title="No recent activity" detail="Recorded teacher activity will appear here." />}</div></article>
          <article className="sea-teacher-panel"><PanelHeading icon={LifeBuoy} title="Quick Actions" /><div className="sea-teacher-quick-actions"><button type="button" onClick={() => handleQuickAction("Take Attendance")}><CalendarCheck size={17} /> Take Attendance</button><button type="button" onClick={() => handleQuickAction("Create Assignment")}><FileText size={17} /> Create Assignment</button><button type="button" onClick={() => handleQuickAction("Plan Lesson")}><NotebookPen size={17} /> Plan Lesson</button><button type="button" onClick={() => handleQuickAction("Enter Marks")}><ClipboardCheck size={17} /> Enter Marks</button></div></article>
        </section>

          </>
        ) : (
          <TeacherWorkspace selected={navActive} assignments={assignments}
            students={students} timetable={timetable}
            onBack={() => handleNav(NAV_ITEMS[0])}/>
        )}

        <footer className="sea-teacher-footer"><span>Smart Education Arena · Teacher Workspace</span><span><button type="button" onClick={loadDashboard} disabled={loading}><RefreshCw size={13} /> {loading ? "Refreshing" : "Refresh data"}</button> <button type="button" onClick={() => setNavMessage("Help and support routing is not connected in this source bundle yet.")}><LifeBuoy size={13} /> Help</button></span></footer>
      </main>

      <button className="sea-teacher-floating-assistant" type="button" onClick={() => handleQuickAction("SEA AI Assistant")}><span className="sea-teacher-bot-mark"><Sparkles size={20} /></span><span><strong>SEA AI Assistant</strong><small>How can I help you today?</small></span><ArrowRight size={17} /></button>
      {quickAction && <div className="sea-teacher-action-toast" role="status"><AlertCircle size={16} /><span>{navMessage || `${quickAction} selected.`}</span><button type="button" onClick={() => { setQuickAction(""); setNavMessage(""); }}><X size={15} /></button></div>}
    </div>
  );
}
