import "./App.css";

import TimetableManagement from "./components/TimetableManagement";
import PathwayManagement from "./components/PathwayManagement";
import TeacherDashboard from "./components/TeacherDashboard";
import StudentDashboard from "./components/StudentDashboard";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  LayoutDashboard,
  Users,
  School,
  ClipboardCheck,
  Monitor,
  FileText,
  GraduationCap,
  ShieldAlert,
  BarChart3,
  CalendarDays,
  BookOpen,
} from "lucide-react";



const API = "";

async function apiFetch(url, options = {}) {
  return fetch(url, {
    ...options,
    credentials: "include",
  });
}



const navigationIcons = {
  overview: LayoutDashboard,
  teachers: Users,
  schooldata: School,
  attendance: ClipboardCheck,
  classrooms: Monitor,
  tpad: FileText,
  results: GraduationCap,
  apacs: ShieldAlert,
  reports: BarChart3,
  timetable: CalendarDays,
  pathways: BookOpen,
};





const navItems = [

  { id: "overview", icon: "◫", label: "Overview" },

  { id: "teachers", icon: "♙", label: "Teachers" },
  { id: "schooldata", icon: "▣", label: "Classes & students" },

  { id: "attendance", icon: "◷", label: "Teacher attendance" },

  { id: "classrooms", icon: "⌁", label: "Classroom monitoring" },

  { id: "tpad", icon: "✓", label: "Automated TPAD" },

  { id: "results", icon: "▤", label: "Student results" },

  { id: "apacs", icon: "⚠", label: "APACS security" },

  { id: "reports", icon: "▦", label: "Reports & analytics" },

  { id: "timetable", icon: "▦", label: "Timetable management" },
  { id: "pathways", icon: "◇", label: "Pathways & subject combinations" },

];



function formatDate(value) {

  if (!value) return "—";

  const date = new Date(value);

  return Number.isNaN(date.getTime())

    ? String(value)

    : date.toLocaleString();

}



function StatCard({ label, value, detail, icon, tone = "blue" }) {

  return (

    <article className="stat-card">

      <div className={`stat-icon ${tone}`}>{icon}</div>

      <p className="muted stat-label">{label}</p>

      <div className="stat-value">{value}</div>

      <p className="stat-detail">{detail}</p>

    </article>

  );

}



function EmptyState({ children }) {

  return <div className="empty-state">{children}</div>;

}





function LoginScreen({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [temporaryPassword, setTemporaryPassword] = useState("");
  const [mustChangePassword, setMustChangePassword] = useState(false);
  const [activationRole, setActivationRole] = useState("teacher");
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");

    try {
      if (mustChangePassword && password !== confirmPassword) {
        throw new Error("Your new passwords do not match.");
      }

      const endpoint = mustChangePassword
        ? (activationRole === "student" ? "/auth/student/change-password" : "/auth/teacher/change-password")
        : mode === "login" ? "/auth/login" : "/auth/register";

      const payload = mustChangePassword
        ? {
            username,
            current_password: temporaryPassword,
            new_password: password,
          }
        : mode === "login"
          ? { username, password }
          : { username, email, password };

      const response = await apiFetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          result.detail || result.message || "Authentication failed."
        );
      }

      if (mustChangePassword) {
        setMustChangePassword(false);
        setTemporaryPassword("");
        setPassword("");
        setConfirmPassword("");
        setMessage(
          result.message || "Password updated. Please sign in with your new password."
        );
      } else if (result.requires_password_change) {
        setTemporaryPassword(password);
        setActivationRole(result.user?.role || "teacher");
        setMustChangePassword(true);
        setPassword("");
        setConfirmPassword("");
        setMessage("First login detected. Create your personal password to continue.");
      } else if (mode === "register") {
        setMessage(
          result.message || "Registration received. Await administrator approval."
        );
        setMode("login");
        setPassword("");
      } else {
        onAuthenticated(result.user);
      }
    } catch (err) {
      setError(err.message || "Unable to connect to the SEA server.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="sea-auth-page">
      <section className="sea-auth-card">
        <div className="sea-auth-brand">
          <img src="/kinango-badge.png" alt="Kinango Boys Senior School badge" />
          <div>
            <span>KINANGO BOYS</span>
            <strong>SENIOR SCHOOL</strong>
            <small>SMART EDUCATION ARENA</small>
          </div>
        </div>

        <div className="sea-auth-heading">
          <span className="sea-auth-eyebrow">SECURE SCHOOL PLATFORM</span>
          <h1>
            {mustChangePassword
              ? "Secure your account."
              : mode === "login" ? "Welcome back." : "Create your account."}
          </h1>
          <p>
            {mustChangePassword
              ? "Choose a personal password before entering your SEA workspace."
              : mode === "login"
                ? "Sign in to access your school management workspace."
                : "Register for access to Smart Education Arena."}
          </p>
        </div>

        {message && <div className="sea-auth-message">{message}</div>}
        {error && <div className="sea-auth-error">{error}</div>}

        <form onSubmit={submit} className="sea-auth-form">
          <label htmlFor="sea-username">Username</label>
          <input
            id="sea-username"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            placeholder="Enter your username"
            autoComplete="username"
            minLength={3}
            required
          />

          {mode === "register" && (
            <>
              <label htmlFor="sea-email">Email address</label>
              <input
                id="sea-email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="Enter your email"
                autoComplete="email"
                required
              />
            </>
          )}

          <label htmlFor="sea-password">
            {mustChangePassword ? "New personal password" : "Password"}
          </label>
          <div className="sea-password-wrap">
            <input
              id="sea-password"
              type={showPassword ? "text" : "password"}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder={mustChangePassword ? "Create a strong password" : "Enter your password"}
              autoComplete={mustChangePassword ? "new-password" : mode === "login" ? "current-password" : "new-password"}
              minLength={mustChangePassword || mode === "register" ? 8 : 1}
              required
            />
            <button
              type="button"
              className="sea-password-toggle"
              onClick={() => setShowPassword((value) => !value)}
            >
              {showPassword ? "Hide" : "Show"}
            </button>
          </div>

          {mustChangePassword && (
            <>
              <label htmlFor="sea-confirm-password">Confirm new password</label>
              <input
                id="sea-confirm-password"
                type="password"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
                placeholder="Enter your new password again"
                autoComplete="new-password"
                minLength={8}
                required
              />
              <small>
                Use at least 8 characters with uppercase, lowercase, a number and a special character.
              </small>
            </>
          )}

          <button className="sea-auth-submit" type="submit" disabled={busy}>
            {busy
              ? "Please wait..."
              : mustChangePassword
                ? "Save new password"
                : mode === "login"
                  ? "Sign in to SEA"
                  : "Submit registration"}
          </button>
        </form>

        {!mustChangePassword && <button
          type="button"
          className="sea-auth-switch"
          onClick={() => {
            setMode(mode === "login" ? "register" : "login");
            setError("");
            setMessage("");
          }}
        >
          {mode === "login"
            ? "Need an account? Register here"
            : "Already registered? Sign in"}
        </button>}

        <div className="sea-auth-foot">
          <span>SECURE ACCESS</span>
          <span>·</span>
          <span>AUTHORIZED USERS ONLY</span>
        </div>
      </section>
    </main>
  );
}



function AdminOverview({
  teachers,
  attendance,
  noise,
  highNoise,
  marks,
  appraisals,
  openIncidents,
  averageMark,
  backendOnline,
  setPage,
  isSystemAdmin,
  roleLabel,
}) {
  const shortcuts = [
    ...(isSystemAdmin
      ? [
          {
            id: "user-management",
            label: "User management",
            detail: "Approve accounts",
          },
        ]
      : []),
    ...navItems.filter((item) => item.id !== "overview"),
  ];

  const cards = [
    { label: "Registered teachers", value: teachers.length, detail: "Teacher directory", page: "teachers", tone: "blue" },
    { label: "Attendance events", value: attendance.length, detail: "Recorded events", page: "attendance", tone: "green" },
    { label: "Classroom readings", value: noise.length, detail: "Monitoring records", page: "classrooms", tone: "pink" },
    { label: "Alerts today", value: highNoise.length, detail: "Above configured threshold", page: "classrooms", tone: "red" },
    { label: "Student marks", value: marks.length, detail: "Entered marks", page: "results", tone: "purple" },
    { label: "TPAD drafts", value: appraisals.length, detail: "Appraisal records", page: "tpad", tone: "violet" },
    { label: "Open incidents", value: openIncidents, detail: "Unresolved APACS reports", page: "apacs", tone: "indigo" },
    { label: "Average score", value: `${averageMark.toFixed(1)}%`, detail: "Across entered marks", page: "results", tone: "orange" }
  ];

  return (
    <div className="admin-overview">
      <section className="admin-school-hero">
        <div className="admin-school-hero-content">
          <div className="admin-school-mark">
            <img src="/kinango-badge.png" alt="Kinango Boys Senior School badge" />
          </div>
          <div className="admin-school-hero-text">
            <span className="admin-hero-eyebrow">SMART EDUCATION ARENA</span>
            <h2>KINANGO BOYS SENIOR SCHOOL</h2>
            <p>
            SOARING TO GREATER HEIGHTS
            <span> · </span>
            Management System
            <span> · </span>
            Secure Portal
            <span> · </span>
            {roleLabel}
          </p>
          </div>
          <div className="admin-hero-live">
            <span className={`status-dot ${backendOnline ? "online" : ""}`} />
            {backendOnline ? "SYSTEM LIVE" : "SYSTEM OFFLINE"}
            <small>{new Date().toLocaleDateString(undefined, {
              weekday: "long", day: "2-digit", month: "short", year: "numeric"
            })}</small>
          </div>
        </div>
      </section>

      <section className="admin-section">
        <div className="admin-section-heading">
          <span className="admin-section-dot" />
          <strong>
            {isSystemAdmin
              ? "ADMINISTRATION OVERVIEW"
              : "SCHOOL LEADERSHIP OVERVIEW"}
          </strong>
          <span className="admin-section-rule" />
        </div>
        <div className="admin-stat-grid">
          {cards.slice(0, 4).map((card) => (
            <button
              type="button"
              className={`admin-stat-card ${card.tone}`}
              key={card.label}
              onClick={() => setPage(card.page)}
            >
              <div className="admin-stat-top">
                <span>{card.label}</span>
                <small>LIVE DATA</small>
              </div>
              <strong>{card.value}</strong>
              <div className="admin-stat-footer">
                {card.detail}<span>→</span>
              </div>
            </button>
          ))}
        </div>
      </section>

      <section className="admin-section">
        <div className="admin-section-heading">
          <span className="admin-section-dot" />
          <strong>QUICK ACCESS</strong>
          <span className="admin-section-rule" />
        </div>
        <article className="admin-shortcuts-panel">
          <div className="admin-shortcuts-heading">
            <div>
              <h3>Shortcut Links</h3>
              <p>Open an administration or school module</p>
            </div>
            <span className="admin-shortcut-count">{shortcuts.length} SHORTCUTS</span>
          </div>
          <div className="admin-shortcuts-grid">
            {shortcuts.map((item, index) => {
              const Icon = navigationIcons[item.id] || Users;
              return (
                <button
                  type="button"
                  className={`admin-shortcut admin-shortcut-${index % 7}`}
                  key={item.id}
                  onClick={() => setPage(item.id)}
                >
                  <span className="admin-shortcut-icon">
                    <Icon size={22} strokeWidth={1.8} />
                  </span>
                  <strong>{item.label}</strong>
                  <small>{item.detail || "Open module"}</small>
                </button>
              );
            })}
          </div>
        </article>
      </section>

      <section className="admin-section">
        <div className="admin-section-heading">
          <span className="admin-section-dot" />
          <strong>SCHOOL & STAFF OVERVIEW</strong>
          <span className="admin-section-rule" />
        </div>
        <div className="admin-stat-grid">
          {cards.slice(4).map((card) => (
            <button
              type="button"
              className={`admin-stat-card ${card.tone}`}
              key={card.label}
              onClick={() => setPage(card.page)}
            >
              <div className="admin-stat-top">
                <span>{card.label}</span>
                <small>OVERVIEW</small>
              </div>
              <strong>{card.value}</strong>
              <div className="admin-stat-footer">
                {card.detail}<span>→</span>
              </div>
            </button>
          ))}
        </div>
      </section>

      <div className="admin-system-footer">
        <span className={`status-dot ${backendOnline ? "online" : ""}`} />
        {backendOnline ? "SEA backend connected" : "SEA backend offline"}
        <span>·</span>
        {roleLabel} workspace
      </div>
    </div>
  );
}

function AdminUserManagement() {
  const [users, setUsers] = useState([]);
  const [roles, setRoles] = useState({});
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const roleOptions = [
    "principal", "deputy_principal", "hod", "teacher", "student",
    "parent_guardian", "administrative_staff", "security_duty_officer"
  ];

  async function loadPending(showLoading = true) {
    if (showLoading) setLoading(true);
    setError("");
    try {
      const response = await fetch("/auth/pending", { credentials: "include" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not load pending accounts.");
      setUsers(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || "Could not load pending accounts.");
    } finally {
      if (showLoading) setLoading(false);
    }
  }

  useEffect(() => {
    loadPending(true);

    const refreshTimer = window.setInterval(() => {
      loadPending(false);
    }, 15000);

    return () => window.clearInterval(refreshTimer);
  }, []);

  async function approve(user) {
    const role = roles[user.id] || "teacher";
    setBusyId(user.id);
    setError("");
    setNotice("");
    try {
      const response = await fetch(`/auth/users/${user.id}/approve`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ role })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Approval failed.");
      setNotice(`${user.username} approved as ${role.replaceAll("_", " ")}.`);
      await loadPending();
    } catch (err) {
      setError(err.message || "Approval failed.");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <section className="admin-users-page">
      <div className="admin-section-heading">
        <span className="admin-section-dot" />
        <strong>ACCOUNT ADMINISTRATION</strong>
        <span className="admin-section-rule" />
      </div>
      <article className="admin-shortcuts-panel">
        <div className="admin-shortcuts-heading">
          <div>
            <h3>Pending account approvals</h3>
            <p>Review new registrations and assign the correct role.</p>
          </div>
          <button type="button" className="button secondary" onClick={loadPending} disabled={loading}>
            {loading ? "Loading..." : "Refresh"}
          </button>
        </div>
        {error && <div className="alert error">{error}</div>}
        {notice && <div className="alert success">{notice}</div>}
        {loading ? (
          <div className="admin-users-empty">Loading pending accounts...</div>
        ) : users.length === 0 ? (
          <div className="admin-users-empty">No pending registrations. You're all caught up.</div>
        ) : (
          <div className="admin-users-list">
            {users.map((user) => (
              <div className="admin-user-row" key={user.id}>
                <div className="admin-user-details">
                  <strong>{user.username}</strong>
                  <span>{user.email}</span>
                  <small>Account #{user.id} · Pending approval</small>
                </div>
                <select
                  aria-label={`Role for ${user.username}`}
                  value={roles[user.id] || "teacher"}
                  onChange={(event) => setRoles((previous) => ({
                    ...previous, [user.id]: event.target.value
                  }))}
                >
                  {roleOptions.map((role) => (
                    <option value={role} key={role}>{role.replaceAll("_", " ")}</option>
                  ))}
                </select>
                <button
                  type="button"
                  className="button primary"
                  disabled={busyId === user.id}
                  onClick={() => approve(user)}
                >
                  {busyId === user.id ? "Approving..." : "Approve"}
                </button>
              </div>
            ))}
          </div>
        )}
      </article>
    </section>
  );
}

export default function App() {

  const [currentUser, setCurrentUser] = useState(null);
  const currentRole = String(currentUser?.role || "").trim().toLowerCase();

  const isSystemAdmin = currentRole === "system_admin";

  const isSchoolLeader = [
    "principal",
    "deputy_principal",
    "hod",
    "hod_academics",
  ].includes(currentRole);

  const isManagement = isSystemAdmin || isSchoolLeader;

  const managementRoleLabel = {
    system_admin: "SYSTEM ADMINISTRATOR",
    principal: "CHIEF PRINCIPAL",
    deputy_principal: "DEPUTY PRINCIPAL",
    hod: "HEAD OF DEPARTMENT",
    hod_academics: "HOD ACADEMICS",
  }[currentRole] || "SCHOOL LEADERSHIP";
  const [authChecking, setAuthChecking] = useState(true);



  const [page, setPage] = useState("overview");

  const [teachers, setTeachers] = useState([]);

  const [attendance, setAttendance] = useState([]);

  const [noise, setNoise] = useState([]);
  const [classes, setClasses] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [students, setStudents] = useState([]);
  const [assignments, setAssignments] = useState([]);
  const [schoolFormSaving, setSchoolFormSaving] = useState(false);
  const [classForm, setClassForm] = useState({ class_name: "", academic_year: "2026" });
  const [subjectForm, setSubjectForm] = useState({ subject_name: "" });
  const [studentForm, setStudentForm] = useState({ full_name: "", class_id: "" });
  const [assignmentForm, setAssignmentForm] = useState({ teacher_id: "", class_id: "", subject_id: "" });

  const [backendOnline, setBackendOnline] = useState(false);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const [notice, setNotice] = useState("");

  const [search, setSearch] = useState("");

  const [saving, setSaving] = useState(false);



  const [teacherForm, setTeacherForm] = useState({

    employee_code: "",

    full_name: "",

    email: "",

  });



  // Student results

  const [marks, setMarks] = useState([]);

  const [markForm, setMarkForm] = useState({

    student: "",

    admission: "",

    className: "",

    subject: "",

    score: "",

    outOf: "100",

  });



  // Teacher Performance Appraisal and Development

  const [appraisals, setAppraisals] = useState([]);

  const [tpadForm, setTpadForm] = useState({

    teacher: "",

    period: "Term 1",

    attendance: "",

    lessonPreparation: "",

    observation: "",

    development: "",

  });



  // APACS incident management

  const [incidents, setIncidents] = useState([]);

  const [incidentForm, setIncidentForm] = useState({

    type: "Fire alert",

    location: "",

    severity: "High",

    description: "",

  });



  const [reportMessage, setReportMessage] = useState("");




  useEffect(() => {
    let active = true;

    async function checkSession() {
      try {
        const response = await apiFetch("/auth/me");

        if (response.ok) {
          const account = await response.json();
          if (active) setCurrentUser(account);
        }
      } catch {
        // No active session. The login screen will be shown.
      } finally {
        if (active) setAuthChecking(false);
      }
    }

    checkSession();

    return () => {
      active = false;
    };
  }, []);

  // Load records from the existing Python backend

  const loadData = useCallback(async () => {

    setError("");



    try {

      const results = await Promise.all([

        apiFetch(`${API}/health`),

        apiFetch(`${API}/teachers`),

        apiFetch(`${API}/hardware/attendance`),

        apiFetch(`${API}/hardware/noise`),
        apiFetch(`${API}/classes`),
        apiFetch(`${API}/subjects`),
        apiFetch(`${API}/students`),
        apiFetch(`${API}/teacher-assignments`),

      ]);



      if (results.some((response) => !response.ok)) {

        throw new Error(

          "One or more backend endpoints returned an error."

        );

      }



      const [
        health,
        teacherData,
        attendanceData,
        noiseData,
        classData,
        subjectData,
        studentData,
        assignmentData,
      ] = await Promise.all(

        results.map((response) => response.json())

      );



      setBackendOnline(Boolean(health));

      setTeachers(

        Array.isArray(teacherData) ? teacherData : []

      );

      setAttendance(

        Array.isArray(attendanceData) ? attendanceData : []

      );

      setNoise(

        Array.isArray(noiseData) ? noiseData : []

      );
      setClasses(Array.isArray(classData) ? classData : []);
      setSubjects(Array.isArray(subjectData) ? subjectData : []);
      setStudents(Array.isArray(studentData) ? studentData : []);
      setAssignments(Array.isArray(assignmentData) ? assignmentData : []);

    } catch {

      setBackendOnline(false);

      setError(

        "Cannot load SEA data. Check that your Python backend " +

        "is running at http://127.0.0.1:8000."

      );

    } finally {

      setLoading(false);

    }

  }, []);



  useEffect(() => {
    if (!currentUser) return;

    loadData();

    const timer = setInterval(loadData, 15000);

    return () => clearInterval(timer);
  }, [loadData, currentUser]);




  const handleLogout = async () => {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } catch {
      // Clear the local interface even if the server is unreachable.
    }

    setCurrentUser(null);
    setTeachers([]);
    setAttendance([]);
    setNoise([]);
    setClasses([]);
    setSubjects([]);
    setStudents([]);
    setAssignments([]);
    setLoading(true);
    setError("");
    setNotice("");
    setPage("overview");
  };

  const highNoise = useMemo(

    () =>

      noise.filter(

        (item) =>

          Number(item.noise_db) > Number(item.threshold_db)

      ),

    [noise]

  );



  const filteredTeachers = useMemo(() => {

    const query = search.trim().toLowerCase();



    if (!query) return teachers;



    return teachers.filter((teacher) =>

      [

        teacher.full_name,

        teacher.employee_code,

        teacher.email,

      ].some((value) =>

        String(value || "").toLowerCase().includes(query)

      )

    );

  }, [teachers, search]);



  // Register a teacher through the Python API

  async function registerTeacher(event) {

    event.preventDefault();

    setSaving(true);

    setNotice("");

    setError("");



    try {

      const response = await apiFetch(`${API}/teachers`, {

        method: "POST",

        headers: {

          "Content-Type": "application/json",

        },

        body: JSON.stringify({

          employee_code: teacherForm.employee_code.trim(),

          full_name: teacherForm.full_name.trim(),

          email: teacherForm.email.trim() || null,

        }),

      });



      const data = await response.json().catch(() => ({}));



      if (!response.ok) {

        throw new Error(

          data.detail ||

          `Teacher registration failed (${response.status}).`

        );

      }



      setTeacherForm({

        employee_code: "",

        full_name: "",

        email: "",

      });



      setNotice("Teacher registered successfully.");

      await loadData();

    } catch (err) {

      setError(err.message || "Could not register the teacher.");

    } finally {

      setSaving(false);

    }

  }



  // Shared helper for school records saved through the backend API.
  async function postSchoolRecord(endpoint, payload, successMessage) {
    setSchoolFormSaving(true);
    setNotice("");
    setError("");

    try {
      const response = await apiFetch(`${API}/${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        const detail = Array.isArray(data.detail)
          ? data.detail.map((item) => item.msg || "Invalid input").join(", ")
          : data.detail;
        throw new Error(detail || `Request failed (${response.status}).`);
      }

      setNotice(successMessage);
      await loadData();
      return true;
    } catch (err) {
      setError(err.message || "Could not save this record.");
      return false;
    } finally {
      setSchoolFormSaving(false);
    }
  }

  async function createSchoolClass(event) {
    event.preventDefault();
    const ok = await postSchoolRecord("classes", {
      class_name: classForm.class_name.trim(),
      academic_year: classForm.academic_year.trim(),
    }, "Class saved successfully.");
    if (ok) setClassForm({ class_name: "", academic_year: "2026" });
  }

  async function createSubject(event) {
    event.preventDefault();
    const ok = await postSchoolRecord("subjects", {
      subject_name: subjectForm.subject_name.trim(),
    }, "Subject saved successfully. Its code was generated automatically.");
    if (ok) setSubjectForm({ subject_name: "" });
  }

  async function createStudent(event) {
    event.preventDefault();
    const ok = await postSchoolRecord("students", {
      full_name: studentForm.full_name.trim(),
      class_id: Number(studentForm.class_id),
    }, "Student registered successfully. An admission number was generated automatically.");
    if (ok) setStudentForm({ full_name: "", class_id: "" });
  }

  async function createAssignment(event) {
    event.preventDefault();
    const ok = await postSchoolRecord("teacher-assignments", {
      teacher_id: Number(assignmentForm.teacher_id),
      class_id: Number(assignmentForm.class_id),
      subject_id: Number(assignmentForm.subject_id),
    }, "Teacher assignment saved successfully.");
    if (ok) setAssignmentForm({ teacher_id: "", class_id: "", subject_id: "" });
  }

  // Add a student result

  function addMark(event) {

    event.preventDefault();

    setNotice("");

    setError("");



    const score = Number(markForm.score);

    const outOf = Number(markForm.outOf);



    if (

      !markForm.student.trim() ||

      !markForm.subject.trim() ||

      markForm.score.trim() === "" ||

      markForm.outOf.trim() === "" ||

      !Number.isFinite(score) ||

      !Number.isFinite(outOf) ||

      outOf <= 0 ||

      score < 0 ||

      score > outOf

    ) {

      setError(

        "Enter a student, subject and valid mark within the maximum score."

      );

      return;

    }



    setMarks((previous) => [

      ...previous,

      {

        ...markForm,

        id: `${Date.now()}-${previous.length}`,

        score,

        outOf,

        percentage: (score / outOf) * 100,

      },

    ]);



    setMarkForm({

      student: "",

      admission: "",

      className: "",

      subject: "",

      score: "",

      outOf: "100",

    });



    setNotice("Student result added to this prototype session.");

  }



  // Add a draft TPAD appraisal

  function addAppraisal(event) {

    event.preventDefault();

    setNotice("");

    setError("");



    if (!tpadForm.teacher.trim()) {

      setError("Enter the teacher's name or staff code.");

      return;

    }



    setAppraisals((previous) => [

      ...previous,

      {

        ...tpadForm,

        id: `${Date.now()}-${previous.length}`,

        createdAt: new Date().toISOString(),

      },

    ]);



    setTpadForm({

      teacher: "",

      period: "Term 1",

      attendance: "",

      lessonPreparation: "",

      observation: "",

      development: "",

    });



    setNotice(

      "Draft appraisal added. Verify evidence before official use."

    );

  }



  // Log an APACS security incident

  function addIncident(event) {

    event.preventDefault();

    setNotice("");

    setError("");



    if (

      !incidentForm.location.trim() ||

      !incidentForm.description.trim()

    ) {

      setError("Enter the incident location and a description.");

      return;

    }



    setIncidents((previous) => [

      {

        ...incidentForm,

        id: `${Date.now()}-${previous.length}`,

        createdAt: new Date().toISOString(),

        status: "Open",

      },

      ...previous,

    ]);



    setIncidentForm({

      type: "Fire alert",

      location: "",

      severity: "High",

      description: "",

    });



    setNotice("Incident logged in this prototype session.");

  }



  // Update an incident's response status

  function updateIncidentStatus(id, status) {

    setIncidents((previous) =>

      previous.map((incident) =>

        incident.id === id

          ? { ...incident, status }

          : incident

      )

    );



    setNotice("Incident status updated.");

    setError("");

  }



  // Student performance analytics

  const averageMark = marks.length

    ? marks.reduce(

        (sum, mark) => sum + mark.percentage,

        0

      ) / marks.length

    : 0;



  const studentsNeedingSupport = new Set(

    marks

      .filter((mark) => mark.percentage < 40)

      .map((mark) => mark.admission || mark.student)

  ).size;



  const openIncidents = incidents.filter(

    (incident) => incident.status !== "Resolved"

  ).length;



  const pageTitle = page === "user-management" ? "User management" : (navItems.find((item) => item.id === page)?.label || "Overview");

  if (authChecking) {
    return (
      <main className="sea-auth-loading">
        <img src="/kinango-badge.png" alt="" />
        <h2>SMART EDUCATION ARENA</h2>
        <p>Securing your workspace...</p>
      </main>
    );
  }

  if (!currentUser) {
    return <LoginScreen onAuthenticated={setCurrentUser} />;
  }

  if (String(currentUser.role || "").toLowerCase() === "student") {
    return <StudentDashboard currentUser={currentUser} onLogout={handleLogout} />;
  }

  if (String(currentUser.role || "").toLowerCase() === "teacher") {
    return (
      <div className="sea-teacher-app-shell">
        <div className="sea-session-bar">
          <span>
            Signed in as <strong>{currentUser.username}</strong>
            <small>Teacher workspace</small>
          </span>
          <button type="button" onClick={handleLogout}>Sign out</button>
        </div>

        <TeacherDashboard currentUser={currentUser} onLogout={handleLogout} />
      </div>
    );
  }

  return (
    <div className={`sea-app ${isSystemAdmin ? "sea-admin-app" : ""}`}>
      <div className="sea-session-bar">
        <span>
          Signed in as <strong>{currentUser.username}</strong>
          <small>{String(currentUser.role || "").replaceAll("_", " ")}</small>
        </span>
        <button type="button" onClick={handleLogout}>Sign out</button>
      </div>

      <aside className="sidebar">

        <div className="school-brand">

  <div className="school-badge-frame">

    <img

      src="/kinango-badge.png"

      alt="Kinango Boys Senior School badge"

      className="school-badge"

    />

  </div>

  <div className="school-brand-name">

    <h2>KINANGO BOYS</h2>

    <p>SENIOR SCHOOL</p>

  </div>

  <div className="sea-brand-label">

    <span className="sea-brand-dot"></span>

    SMART EDUCATION ARENA

  </div>

  <div className="school-motto">

    SOARING TO GREATER HEIGHTS

  </div>

</div>



        {isSystemAdmin && (
          <div className="admin-profile-card">
            <div className="admin-avatar" aria-hidden="true">
              {(currentUser.username || "A").slice(0, 1).toUpperCase()}
            </div>
            <div className="admin-profile-copy">
              <span>SYSTEM ADMINISTRATOR</span>
              <strong>{currentUser.username}</strong>
              <small>Full platform access</small>
            </div>
          </div>
        )}

        <div className="brand">

          <div className="brand-mark">S</div>

          <div>

            <strong>SEA</strong>

            <span>SMART EDUCATION ARENA</span>

          </div>

        </div>



        <div className="school-label">{isSystemAdmin ? "ADMINISTRATION" : "SCHOOL MANAGEMENT"}</div>



        <nav className="navigation">

          {navItems.map((item) => (

            <button

              key={item.id}

              className={`nav-link ${

                page === item.id ? "active" : ""

              }`}

              onClick={() => {

                setPage(item.id);

                setNotice("");

                setError("");

              }}

            >

              <span className="nav-icon">
                {(() => {
                  const Icon = navigationIcons[item.id] || LayoutDashboard;
                  return <Icon size={18} strokeWidth={1.8} />;
                })()}
              </span>

              {item.label}



              {item.id === "classrooms" &&

                highNoise.length > 0 && (

                  <span className="nav-count">

                    {highNoise.length}

                  </span>

                )}



              {item.id === "apacs" &&

                openIncidents > 0 && (

                  <span className="nav-count">

                    {openIncidents}

                  </span>

                )}

            </button>

          ))}

          {isSystemAdmin && (
            <button
              type="button"
              className={`nav-link ${page === "user-management" ? "active" : ""}`}
              onClick={() => {
                setPage("user-management");
                setNotice("");
                setError("");
              }}
            >
              <span className="nav-icon"><Users size={18} strokeWidth={1.8} /></span>
              User management
            </button>
          )}

        </nav>



        <div className="sidebar-bottom">

          <div className="sidebar-status">

            <span

              className={`status-dot ${

                backendOnline ? "online" : ""

              }`}

            />

            <div>

              <strong>

                {backendOnline

                  ? "Backend connected"

                  : "Backend offline"}

              </strong>

              <span>SEA local server</span>

            </div>

          </div>



          <p className="sidebar-footer">

            SMARTER SCHOOLS. BETTER FUTURES.

          </p>

        </div>

      </aside>



      <main className="main-area">

        <header className="topbar">

          <div>

            <div className="breadcrumb">

              SEA / {pageTitle}

            </div>

            <h1>
              {isManagement && page === "overview"
                ? "Management Dashboard"
                : pageTitle}
            </h1>

            <p className="muted">

              {isManagement && page === "overview"
                ? "School leadership and administration overview."
                : "Your school's operations at a glance."}

            </p>

          </div>



          <div className="topbar-actions">

            <div

              className={`connection-pill ${

                backendOnline ? "connected" : ""

              }`}

            >

              <span className="status-dot" />

              {backendOnline ? "System online" : "System offline"}

            </div>



            <button

              className="button secondary"

              onClick={loadData}

              disabled={loading}

            >

              {loading ? "Loading..." : "↻ Refresh"}

            </button>

          </div>

        </header>



        {error && (

          <div className="alert error" role="alert">

            {error}

          </div>

        )}



        {notice && (

          <div className="alert success" role="status">

            {notice}

          </div>

        )}



        {page === "user-management" && isSystemAdmin && <AdminUserManagement />}

{page === "timetable" && <TimetableManagement />}
{page === "pathways" && <PathwayManagement />}

        {/* OVERVIEW */}

        {page === "overview" && (
            isManagement ? (
              <AdminOverview
            teachers={teachers}
            attendance={attendance}
            noise={noise}
            highNoise={highNoise}
            marks={marks}
            appraisals={appraisals}
            openIncidents={openIncidents}
            averageMark={averageMark}
            backendOnline={backendOnline}
            setPage={setPage}
          isSystemAdmin={isSystemAdmin}
            roleLabel={managementRoleLabel}
          />
            ) : (
              <div className="legacy-overview">

            <section className="welcome-banner">

              <div>

                <span className="eyebrow">

                  SCHOOL INTELLIGENCE PLATFORM

                </span>

                <h2>Welcome to Smart Education Arena.</h2>

                <p>

                  Monitor school activity, manage teacher records,

                  review student results and identify classroom

                  and security alerts from one central workspace.

                </p>

              </div>



              <div className="welcome-symbol">

                SEA<span>✦</span>

              </div>

            </section>



            <section className="stats-grid">

              <StatCard

                label="Registered teachers"

                value={teachers.length}

                detail="Teacher directory"

                icon="♙"

              />



              <StatCard

                label="Attendance events"

                value={attendance.length}

                detail="Recorded entry and exit events"

                icon="◷"

                tone="green"

              />



              <StatCard

                label="Noise readings"

                value={noise.length}

                detail="Classroom monitoring records"

                icon="⌁"

                tone="purple"

              />



              <StatCard

                label="Above threshold"

                value={highNoise.length}

                detail="Readings above configured limit"

                icon="!"

                tone="orange"

              />

            </section>



            <section className="stats-grid">

              <StatCard

                label="Student marks"

                value={marks.length}

                detail="Current prototype session"

                icon="▤"

                tone="purple"

              />



              <StatCard

                label="TPAD drafts"

                value={appraisals.length}

                detail="Appraisal records"

                icon="✓"

                tone="green"

              />



              <StatCard

                label="Open incidents"

                value={openIncidents}

                detail="Unresolved APACS reports"

                icon="⚠"

                tone="orange"

              />



              <StatCard

                label="Average student score"

                value={`${averageMark.toFixed(1)}%`}

                detail="Across entered marks"

                icon="◔"

              />

            </section>



            <section className="content-grid">

              <article className="panel">

                <div className="panel-heading">

                  <div>

                    <h3>Recent attendance</h3>

                    <p className="muted">

                      Latest recorded sensor events

                    </p>

                  </div>



                  <button

                    className="text-button"

                    onClick={() => setPage("attendance")}

                  >

                    View all →

                  </button>

                </div>



                {attendance.length === 0 ? (

                  <EmptyState>

                    No attendance events recorded yet.

                  </EmptyState>

                ) : (

                  <div className="table-wrap">

                    <table>

                      <thead>

                        <tr>

                          <th>Teacher ID</th>

                          <th>Event</th>

                          <th>Classroom</th>

                          <th>Time</th>

                        </tr>

                      </thead>



                      <tbody>

                        {attendance

                          .slice(-5)

                          .reverse()

                          .map((item, index) => (

                            <tr key={item.id ?? index}>

                              <td>

                                #{item.teacher_id ?? "—"}

                              </td>

                              <td>

                                <span className="tag">

                                  {item.event_type || "Event"}

                                </span>

                              </td>

                              <td>{item.classroom || "—"}</td>

                              <td>

                                {formatDate(

                                  item.timestamp || item.created_at

                                )}

                              </td>

                            </tr>

                          ))}

                      </tbody>

                    </table>

                  </div>

                )}

              </article>



              <article className="panel">

                <div className="panel-heading">

                  <div>

                    <h3>Classroom alerts</h3>

                    <p className="muted">

                      Readings above their thresholds

                    </p>

                  </div>



                  <span className="alert-counter">

                    {highNoise.length}

                  </span>

                </div>



                {highNoise.length === 0 ? (

                  <EmptyState>

                    No readings above threshold in current records.

                  </EmptyState>

                ) : (

                  <div className="alert-list">

                    {highNoise

                      .slice(-5)

                      .reverse()

                      .map((item, index) => (

                        <div

                          className="alert-item"

                          key={item.id ?? index}

                        >

                          <div className="alert-icon">!</div>



                          <div className="alert-info">

                            <strong>

                              {item.classroom ||

                                "Unspecified classroom"}

                            </strong>

                            <span>

                              {formatDate(

                                item.timestamp || item.created_at

                              )}

                            </span>

                          </div>



                          <strong className="noise-reading">

                            {item.noise_db} dB

                          </strong>

                        </div>

                      ))}

                  </div>

                )}



                <button

                  className="button secondary full-width"

                  onClick={() => setPage("classrooms")}

                >

                  Open classroom monitoring

                </button>

              </article>

            </section>



            <div className="footnote">

              <span

                className={`status-dot ${

                  backendOnline ? "online" : ""

                }`}

              />

              Dashboard refreshes backend data every 15 seconds.

              New marks, TPAD drafts and manually logged APACS

              incidents are currently held in browser memory.

            </div>

          </div>
          )
        )}        {/* TEACHERS */}

        {page === "teachers" && (

          <section className="panel page-panel">

            <div className="panel-heading">

              <div>

                <h3>Teacher directory</h3>

                <p className="muted">

                  Register and find teacher records.

                </p>

              </div>



              <span className="tag">

                {teachers.length} teachers

              </span>

            </div>



            <form

              className="teacher-form"

              onSubmit={registerTeacher}

            >

              <label>

                Employee code *

                <input

                  required

                  value={teacherForm.employee_code}

                  onChange={(e) =>

                    setTeacherForm({

                      ...teacherForm,

                      employee_code: e.target.value,

                    })

                  }

                  placeholder="e.g. SEA001"

                />

              </label>



              <label>

                Full name *

                <input

                  required

                  value={teacherForm.full_name}

                  onChange={(e) =>

                    setTeacherForm({

                      ...teacherForm,

                      full_name: e.target.value,

                    })

                  }

                  placeholder="Teacher's full name"

                />

              </label>



              <label>

                Email address

                <input

                  type="email"

                  value={teacherForm.email}

                  onChange={(e) =>

                    setTeacherForm({

                      ...teacherForm,

                      email: e.target.value,

                    })

                  }

                  placeholder="teacher@school.ac.ke"

                />

              </label>



              <button

                className="button primary"

                disabled={saving || !backendOnline}

              >

                {saving

                  ? "Registering..."

                  : "+ Register teacher"}

              </button>

            </form>



            <div className="search-row">

              <input

                value={search}

                onChange={(e) => setSearch(e.target.value)}

                placeholder="Search by name, employee code or email..."

                aria-label="Search teachers"

              />

            </div>



            {filteredTeachers.length === 0 ? (

              <EmptyState>

                {teachers.length === 0

                  ? "No teachers registered yet. Use the form above to add one."

                  : "No teachers match your search."}

              </EmptyState>

            ) : (

              <div className="table-wrap">

                <table>

                  <thead>

                    <tr>

                      <th>Employee code</th>

                      <th>Full name</th>

                      <th>Email</th>

                      <th>Record ID</th>

                    </tr>

                  </thead>



                  <tbody>

                    {filteredTeachers.map((teacher, index) => (

                      <tr key={teacher.id ?? index}>

                        <td>

                          <strong>

                            {teacher.employee_code || "—"}

                          </strong>

                        </td>

                        <td>{teacher.full_name || "—"}</td>

                        <td>{teacher.email || "—"}</td>

                        <td>#{teacher.id ?? "—"}</td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}

          </section>

        )}



        {/* TEACHER ATTENDANCE */}

        {page === "attendance" && (

          <section className="panel page-panel">

            <div className="panel-heading">

              <div>

                <h3>Teacher attendance records</h3>

                <p className="muted">

                  Events received from the attendance API.

                </p>

              </div>



              <span className="tag">

                {attendance.length} events

              </span>

            </div>



            {attendance.length === 0 ? (

              <EmptyState>

                No attendance events yet. Connect a sensor or

                submit a test event using the backend API docs.

              </EmptyState>

            ) : (

              <div className="table-wrap">

                <table>

                  <thead>

                    <tr>

                      <th>Teacher ID</th>

                      <th>Event type</th>

                      <th>Sensor</th>

                      <th>Classroom</th>

                      <th>Recorded at</th>

                    </tr>

                  </thead>



                  <tbody>

                    {[...attendance].reverse().map((item, index) => (

                      <tr key={item.id ?? index}>

                        <td>#{item.teacher_id ?? "—"}</td>

                        <td>

                          <span className="tag">

                            {item.event_type || "—"}

                          </span>

                        </td>

                        <td>{item.sensor_id || "—"}</td>

                        <td>{item.classroom || "—"}</td>

                        <td>

                          {formatDate(

                            item.timestamp || item.created_at

                          )}

                        </td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}

          </section>

        )}



        {/* CLASSROOM MONITORING */}

        {page === "classrooms" && (

          <section className="panel page-panel">

            <div className="panel-heading">

              <div>

                <h3>Classroom monitoring</h3>

                <p className="muted">

                  Review noise readings and configured thresholds.

                </p>

              </div>



              <span className="tag">

                {noise.length} readings

              </span>

            </div>



            {noise.length === 0 ? (

              <EmptyState>

                No noise readings yet. Submit a test reading

                through the backend API docs to see it here.

              </EmptyState>

            ) : (

              <div className="table-wrap">

                <table>

                  <thead>

                    <tr>

                      <th>Classroom</th>

                      <th>Noise level</th>

                      <th>Threshold</th>

                      <th>Status</th>

                      <th>Buzzer flag</th>

                      <th>Recorded at</th>

                    </tr>

                  </thead>



                  <tbody>

                    {[...noise].reverse().map((item, index) => {

                      const exceeded =

                        Number(item.noise_db) >

                        Number(item.threshold_db);



                      return (

                        <tr key={item.id ?? index}>

                          <td>{item.classroom || "—"}</td>

                          <td>

                            <strong>

                              {item.noise_db ?? "—"} dB

                            </strong>

                          </td>

                          <td>

                            {item.threshold_db ?? "—"} dB

                          </td>

                          <td>

                            <span

                              className={`tag ${

                                exceeded

                                  ? "tag-danger"

                                  : "tag-green"

                              }`}

                            >

                              {exceeded

                                ? "Above threshold"

                                : "Within threshold"}

                            </span>

                          </td>

                          <td>

                            {item.buzzer_activated

                              ? "Activated flag"

                              : "Not flagged"}

                          </td>

                          <td>

                            {formatDate(

                              item.timestamp || item.created_at

                            )}

                          </td>

                        </tr>

                      );

                    })}

                  </tbody>

                </table>

              </div>

            )}



            <p className="footnote">

              The buzzer field reflects the value recorded by

              the backend. This dashboard does not activate

              physical hardware by itself.

            </p>

          </section>

        )}



        {/* AUTOMATED TPAD */}

        {page === "tpad" && (

          <section className="panel page-panel">

            <div className="panel-heading">

              <div>

                <h3>Automated TPAD workspace</h3>

                <p className="muted">

                  Prepare teacher appraisal records using

                  documented evidence.

                </p>

              </div>



              <span className="tag">

                {appraisals.length} draft records

              </span>

            </div>



            <form

              className="teacher-form"

              onSubmit={addAppraisal}

            >

              <label>

                Teacher name / staff code *

                <input

                  required

                  value={tpadForm.teacher}

                  onChange={(e) =>

                    setTpadForm({

                      ...tpadForm,

                      teacher: e.target.value,

                    })

                  }

                  placeholder="Teacher's name or code"

                />

              </label>



              <label>

                Appraisal period

                <select

                  value={tpadForm.period}

                  onChange={(e) =>

                    setTpadForm({

                      ...tpadForm,

                      period: e.target.value,

                    })

                  }

                >

                  <option>Term 1</option>

                  <option>Term 2</option>

                  <option>Term 3</option>

                  <option>Annual review</option>

                </select>

              </label>



              <label>

                Attendance evidence

                <textarea

                  value={tpadForm.attendance}

                  onChange={(e) =>

                    setTpadForm({

                      ...tpadForm,

                      attendance: e.target.value,

                    })

                  }

                  placeholder="Verified attendance summary"

                  rows={2}

                />

              </label>



              <label>

                Lesson preparation

                <textarea

                  value={tpadForm.lessonPreparation}

                  onChange={(e) =>

                    setTpadForm({

                      ...tpadForm,

                      lessonPreparation: e.target.value,

                    })

                  }

                  placeholder="Schemes of work, lesson plans..."

                  rows={2}

                />

              </label>



              <label>

                Classroom observation

                <textarea

                  value={tpadForm.observation}

                  onChange={(e) =>

                    setTpadForm({

                      ...tpadForm,

                      observation: e.target.value,

                    })

                  }

                  placeholder="Observation notes and evidence"

                  rows={2}

                />

              </label>



              <label>

                Professional development

                <textarea

                  value={tpadForm.development}

                  onChange={(e) =>

                    setTpadForm({

                      ...tpadForm,

                      development: e.target.value,

                    })

                  }

                  placeholder="Training and development activities"

                  rows={2}

                />

              </label>



              <button className="button primary">

                Save draft appraisal

              </button>

            </form>



            {appraisals.length === 0 ? (

              <EmptyState>

                No appraisal drafts created in this session.

              </EmptyState>

            ) : (

              <div className="table-wrap">

                <table>

                  <thead>

                    <tr>

                      <th>Teacher</th>

                      <th>Period</th>

                      <th>Attendance</th>

                      <th>Preparation</th>

                      <th>Observation</th>

                      <th>Development</th>

                      <th>Created</th>

                    </tr>

                  </thead>



                  <tbody>

                    {appraisals.map((item) => (

                      <tr key={item.id}>

                        <td>{item.teacher}</td>

                        <td>{item.period}</td>

                        <td>{item.attendance || "Not entered"}</td>

                        <td>

                          {item.lessonPreparation || "Not entered"}

                        </td>

                        <td>{item.observation || "Not entered"}</td>

                        <td>{item.development || "Not entered"}</td>

                        <td>{formatDate(item.createdAt)}</td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}



            <p className="footnote">

              Draft assistance only. Authorized teachers and

              appraisers must verify evidence and follow the

              applicable official appraisal process.

            </p>

          </section>

        )}



        {/* STUDENT RESULTS */}

        {page === "results" && (

          <section className="panel page-panel">

            <div className="panel-heading">

              <div>

                <h3>Student results and analytics</h3>

                <p className="muted">

                  Record marks and explore performance indicators.

                </p>

              </div>



              <span className="tag">

                {marks.length} marks recorded

              </span>

            </div>



            <section className="stats-grid">

              <StatCard

                label="Marks entered"

                value={marks.length}

                detail="Records in this session"

                icon="▤"

              />



              <StatCard

                label="Average score"

                value={`${averageMark.toFixed(1)}%`}

                detail="Average of entered marks"

                icon="◔"

                tone="green"

              />



              <StatCard

                label="Students needing review"

                value={studentsNeedingSupport}

                detail="Students with a recorded score below 40%"

                icon="!"

                tone="orange"

              />

            </section>



            <form

              className="teacher-form"

              onSubmit={addMark}

            >

              <label>

                Student name *

                <input

                  required

                  value={markForm.student}

                  onChange={(e) =>

                    setMarkForm({

                      ...markForm,

                      student: e.target.value,

                    })

                  }

                  placeholder="Student name"

                />

              </label>



              <label>

                Admission number

                <input

                  value={markForm.admission}

                  onChange={(e) =>

                    setMarkForm({

                      ...markForm,

                      admission: e.target.value,

                    })

                  }

                  placeholder="e.g. ADM001"

                />

              </label>



              <label>

                Class

                <input

                  value={markForm.className}

                  onChange={(e) =>

                    setMarkForm({

                      ...markForm,

                      className: e.target.value,

                    })

                  }

                  placeholder="e.g. Form 3 East"

                />

              </label>



              <label>

                Subject *

                <input

                  required

                  value={markForm.subject}

                  onChange={(e) =>

                    setMarkForm({

                      ...markForm,

                      subject: e.target.value,

                    })

                  }

                  placeholder="e.g. Mathematics"

                />

              </label>



              <label>

                Score *

                <input

                  required

                  type="number"

                  min="0"

                  step="any"

                  value={markForm.score}

                  onChange={(e) =>

                    setMarkForm({

                      ...markForm,

                      score: e.target.value,

                    })

                  }

                  placeholder="e.g. 76"

                />

              </label>



              <label>

                Maximum score *

                <input

                  required

                  type="number"

                  min="0.01"

                  step="any"

                  value={markForm.outOf}

                  onChange={(e) =>

                    setMarkForm({

                      ...markForm,

                      outOf: e.target.value,

                    })

                  }

                />

              </label>



              <button className="button primary">

                + Record result

              </button>

            </form>



            {marks.length === 0 ? (

              <EmptyState>

                No marks entered yet. Add a result above to

                see the student performance table.

              </EmptyState>

            ) : (

              <div className="table-wrap">

                <table>

                  <thead>

                    <tr>

                      <th>Student</th>

                      <th>Admission</th>

                      <th>Class</th>

                      <th>Subject</th>

                      <th>Score</th>

                      <th>Percentage</th>

                      <th>Review flag</th>

                    </tr>

                  </thead>



                  <tbody>

                    {marks.map((mark) => (

                      <tr key={mark.id}>

                        <td>{mark.student}</td>

                        <td>{mark.admission || "—"}</td>

                        <td>{mark.className || "—"}</td>

                        <td>{mark.subject}</td>

                        <td>

                          {mark.score} / {mark.outOf}

                        </td>

                        <td>

                          {mark.percentage.toFixed(1)}%

                        </td>

                        <td>

                          <span

                            className={`tag ${

                              mark.percentage < 40

                                ? "tag-danger"

                                : "tag-green"

                            }`}

                          >

                            {mark.percentage < 40

                              ? "Review support needs"

                              : "Recorded"}

                          </span>

                        </td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}



            <p className="footnote">

              The average treats every mark as one equally

              weighted record. The 40% review flag is a

              demonstration threshold, not an official grading

              policy. Configure grading and subject weighting

              before operational use.

            </p>

          </section>

        )}



        {/* APACS SECURITY */}

        {page === "apacs" && (

          <section className="panel page-panel">

            <div className="panel-heading">

              <div>

                <h3>APACS emergency and security centre</h3>

                <p className="muted">

                  Arson Prevention and Control System —

                  incident logging and response tracking.

                </p>

              </div>



              <span className="tag tag-danger">

                {openIncidents} unresolved incidents

              </span>

            </div>



            <div className="alert error">

              Prototype incident log. This page does not

              automatically detect fires, contact emergency

              services or activate physical alarms.

            </div>



            <form

              className="teacher-form"

              onSubmit={addIncident}

            >

              <label>

                Incident type

                <select

                  value={incidentForm.type}

                  onChange={(e) =>

                    setIncidentForm({

                      ...incidentForm,

                      type: e.target.value,

                    })

                  }

                >

                  <option>Fire alert</option>

                  <option>Smoke detected</option>

                  <option>Unauthorized entry</option>

                  <option>Security threat</option>

                  <option>Manual emergency report</option>

                  <option>Other</option>

                </select>

              </label>



              <label>

                Location *

                <input

                  required

                  value={incidentForm.location}

                  onChange={(e) =>

                    setIncidentForm({

                      ...incidentForm,

                      location: e.target.value,

                    })

                  }

                  placeholder="e.g. Science laboratory"

                />

              </label>



              <label>

                Severity

                <select

                  value={incidentForm.severity}

                  onChange={(e) =>

                    setIncidentForm({

                      ...incidentForm,

                      severity: e.target.value,

                    })

                  }

                >

                  <option>Low</option>

                  <option>Medium</option>

                  <option>High</option>

                  <option>Critical</option>

                </select>

              </label>



              <label>

                Incident description *

                <textarea

                  required

                  value={incidentForm.description}

                  onChange={(e) =>

                    setIncidentForm({

                      ...incidentForm,

                      description: e.target.value,

                    })

                  }

                  placeholder="Describe what was reported or detected"

                  rows={3}

                />

              </label>



              <button className="button primary">

                + Log incident

              </button>

            </form>



            {incidents.length === 0 ? (

              <EmptyState>

                No incidents logged in this session.

              </EmptyState>

            ) : (

              <div className="table-wrap">

                <table>

                  <thead>

                    <tr>

                      <th>Type</th>

                      <th>Location</th>

                      <th>Severity</th>

                      <th>Description</th>

                      <th>Reported at</th>

                      <th>Status</th>

                      <th>Update status</th>

                    </tr>

                  </thead>



                  <tbody>

                    {incidents.map((incident) => (

                      <tr key={incident.id}>

                        <td>{incident.type}</td>

                        <td>{incident.location}</td>

                        <td>

                          <span

                            className={`tag ${

                              ["High", "Critical"].includes(

                                incident.severity

                              )

                                ? "tag-danger"

                                : ""

                            }`}

                          >

                            {incident.severity}

                          </span>

                        </td>

                        <td>{incident.description}</td>

                        <td>{formatDate(incident.createdAt)}</td>

                        <td>{incident.status}</td>

                        <td>

                          <select

                            aria-label={

                              `Update status for ${incident.type}`

                            }

                            value={incident.status}

                            onChange={(e) =>

                              updateIncidentStatus(

                                incident.id,

                                e.target.value

                              )

                            }

                          >

                            <option>Open</option>

                            <option>Acknowledged</option>

                            <option>Responding</option>

                            <option>Resolved</option>

                          </select>

                        </td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}

          </section>

        )}



        {/* CLASSES, SUBJECTS, STUDENTS AND TEACHER ASSIGNMENTS */}
        {page === "schooldata" && (
          <section className="panel page-panel">
            <div className="panel-heading">
              <div>
                <h3>Classes, subjects and students</h3>
                <p className="muted">These records are saved in the SEA backend database and reloaded from the API.</p>
              </div>
              <span className="tag">{students.length} students</span>
            </div>

            <div className="stats-grid">
              <StatCard label="Classes" value={classes.length} detail="Academic-year groups" icon="▣" />
              <StatCard label="Subjects" value={subjects.length} detail="Registered subjects" icon="▤" tone="green" />
              <StatCard label="Students" value={students.length} detail="Registered learners" icon="♙" tone="purple" />
              <StatCard label="Assignments" value={assignments.length} detail="Teacher/class/subject links" icon="✓" tone="orange" />
            </div>

            <div className="panel-heading">
              <div><h3>Create a class</h3><p className="muted">Create the class before registering students.</p></div>
            </div>
            <form className="teacher-form" onSubmit={createSchoolClass}>
              <label>Class name *
                <input required maxLength={50} value={classForm.class_name}
                  onChange={(e) => setClassForm({ ...classForm, class_name: e.target.value })}
                  placeholder="e.g. Grade 10 East" />
              </label>
              <label>Academic year *
                <input required maxLength={20} value={classForm.academic_year}
                  onChange={(e) => setClassForm({ ...classForm, academic_year: e.target.value })}
                  placeholder="e.g. 2026" />
              </label>
              <button className="button primary" type="submit" disabled={schoolFormSaving}>
                {schoolFormSaving ? "Saving..." : "Save class"}
              </button>
            </form>

            <div className="table-wrap">
              <table>
                <thead><tr><th>Class</th><th>Academic year</th><th>Record ID</th></tr></thead>
                <tbody>
                  {classes.length === 0 ? <tr><td colSpan="3"><EmptyState>No classes yet. Create your first class above.</EmptyState></td></tr>
                    : classes.map((item) => <tr key={item.id}><td>{item.class_name}</td><td>{item.academic_year}</td><td>{item.id}</td></tr>)}
                </tbody>
              </table>
            </div>

            <div className="panel-heading">
              <div><h3>Register a subject</h3><p className="muted">SEA automatically generates a unique subject code.</p></div>
            </div>
            <form className="teacher-form" onSubmit={createSubject}>
              <label>Subject name *
                <input required maxLength={100} value={subjectForm.subject_name}
                  onChange={(e) => setSubjectForm({ ...subjectForm, subject_name: e.target.value })}
                  placeholder="e.g. Mathematics" />
              </label>
              <button className="button primary" type="submit" disabled={schoolFormSaving}>
                {schoolFormSaving ? "Saving..." : "Save subject"}
              </button>
            </form>

            <div className="table-wrap">
              <table>
                <thead><tr><th>Subject</th><th>Code</th><th>Record ID</th></tr></thead>
                <tbody>
                  {subjects.length === 0 ? <tr><td colSpan="3"><EmptyState>No subjects registered yet.</EmptyState></td></tr>
                    : subjects.map((item) => <tr key={item.id}><td>{item.subject_name}</td><td>{item.subject_code}</td><td>{item.id}</td></tr>)}
                </tbody>
              </table>
            </div>

            <div className="panel-heading">
              <div><h3>Register a student</h3><p className="muted">Admission numbers are generated automatically. Choose an existing class.</p></div>
            </div>
            <form className="teacher-form" onSubmit={createStudent}>
              <label>Student full name *
                <input required minLength={2} maxLength={150} value={studentForm.full_name}
                  onChange={(e) => setStudentForm({ ...studentForm, full_name: e.target.value })}
                  placeholder="Enter full name" />
              </label>
              <label>Class *
                <select required value={studentForm.class_id}
                  onChange={(e) => setStudentForm({ ...studentForm, class_id: e.target.value })}>
                  <option value="">Select a class</option>
                  {classes.map((item) => <option key={item.id} value={item.id}>{item.class_name} — {item.academic_year}</option>)}
                </select>
              </label>
              <button className="button primary" type="submit" disabled={schoolFormSaving || classes.length === 0}>
                {schoolFormSaving ? "Saving..." : "Register student"}
              </button>
              {classes.length === 0 && <p className="muted">Create a class before registering a student.</p>}
            </form>

            <div className="table-wrap">
              <table>
                <thead><tr><th>Admission no.</th><th>Student</th><th>Class</th><th>Year</th></tr></thead>
                <tbody>
                  {students.length === 0 ? <tr><td colSpan="4"><EmptyState>No students registered yet.</EmptyState></td></tr>
                    : students.map((item) => <tr key={item.id}><td>{item.admission_number}</td><td>{item.full_name}</td><td>{item.class_name}</td><td>{item.academic_year}</td></tr>)}
                </tbody>
              </table>
            </div>

            <div className="panel-heading">
              <div><h3>Assign a teacher</h3><p className="muted">Link a registered teacher to a class and subject.</p></div>
            </div>
            <form className="teacher-form" onSubmit={createAssignment}>
              <label>Teacher *
                <select required value={assignmentForm.teacher_id}
                  onChange={(e) => setAssignmentForm({ ...assignmentForm, teacher_id: e.target.value })}>
                  <option value="">Select a teacher</option>
                  {teachers.map((item) => <option key={item.id} value={item.id}>{item.full_name} ({item.employee_code})</option>)}
                </select>
              </label>
              <label>Class *
                <select required value={assignmentForm.class_id}
                  onChange={(e) => setAssignmentForm({ ...assignmentForm, class_id: e.target.value })}>
                  <option value="">Select a class</option>
                  {classes.map((item) => <option key={item.id} value={item.id}>{item.class_name} — {item.academic_year}</option>)}
                </select>
              </label>
              <label>Subject *
                <select required value={assignmentForm.subject_id}
                  onChange={(e) => setAssignmentForm({ ...assignmentForm, subject_id: e.target.value })}>
                  <option value="">Select a subject</option>
                  {subjects.map((item) => <option key={item.id} value={item.id}>{item.subject_name} ({item.subject_code})</option>)}
                </select>
              </label>
              <button className="button primary" type="submit"
                disabled={schoolFormSaving || teachers.length === 0 || classes.length === 0 || subjects.length === 0}>
                {schoolFormSaving ? "Saving..." : "Save assignment"}
              </button>
            </form>

            <div className="table-wrap">
              <table>
                <thead><tr><th>Teacher</th><th>Class</th><th>Subject</th></tr></thead>
                <tbody>
                  {assignments.length === 0 ? <tr><td colSpan="3"><EmptyState>No teacher assignments yet.</EmptyState></td></tr>
                    : assignments.map((item) => <tr key={item.id}><td>{item.teacher_name}</td><td>{item.class_name}</td><td>{item.subject_name}</td></tr>)}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {/* REPORTS AND ANALYTICS */}

        {page === "reports" && (

          <section className="panel page-panel">

            <div className="panel-heading">

              <div>

                <h3>Reports and analytics centre</h3>

                <p className="muted">

                  Combined summary of the available SEA modules.

                </p>

              </div>

            </div>



            <section className="stats-grid">

              <StatCard

                label="Teachers"

                value={teachers.length}

                detail="Backend records"

                icon="♙"

              />



              <StatCard

                label="Attendance events"

                value={attendance.length}

                detail="Backend records"

                icon="◷"

                tone="green"

              />



              <StatCard

                label="Noise readings"

                value={noise.length}

                detail="Backend records"

                icon="⌁"

                tone="purple"

              />



              <StatCard

                label="Student marks"

                value={marks.length}

                detail="Current browser session"

                icon="▤"

              />



              <StatCard

                label="TPAD drafts"

                value={appraisals.length}

                detail="Current browser session"

                icon="✓"

                tone="green"

              />



              <StatCard

                label="APACS incidents"

                value={incidents.length}

                detail="Current browser session"

                icon="⚠"

                tone="orange"

              />



              <StatCard

                label="Student average"

                value={`${averageMark.toFixed(1)}%`}

                detail="Average of entered marks"

                icon="◔"

              />



              <StatCard

                label="Unresolved incidents"

                value={openIncidents}

                detail="Not yet marked resolved"

                icon="!"

                tone="orange"

              />

            </section>



            <div className="alert">

              Results, TPAD drafts and APACS incidents are

              currently stored in React state. A browser refresh

              clears these records. Persistent reports require

              database storage and appropriate access controls.

            </div>



            <button

              className="button primary"

              onClick={() => {

                setReportMessage(

                  `SEA SUMMARY\n` +

                  `Generated: ${new Date().toLocaleString()}\n` +

                  `Teachers: ${teachers.length}\n` +

                  `Attendance events: ${attendance.length}\n` +

                  `Noise readings: ${noise.length}\n` +

                  `Above-threshold readings: ${highNoise.length}\n` +

                  `Student marks: ${marks.length}\n` +

                  `Average score: ${averageMark.toFixed(1)}%\n` +

                  `Students flagged for review: ${studentsNeedingSupport}\n` +

                  `TPAD drafts: ${appraisals.length}\n` +

                  `APACS incidents: ${incidents.length}\n` +

                  `Unresolved incidents: ${openIncidents}`

                );

              }}

            >

              Generate summary

            </button>



            {reportMessage && (

              <div className="panel">

                <h3>Generated SEA summary</h3>

                <pre

                  style={{

                    whiteSpace: "pre-wrap",

                    overflowWrap: "anywhere",

                    fontFamily: "inherit",

                    lineHeight: 1.8,

                  }}

                >

                  {reportMessage}

                </pre>



                <button

                  className="button secondary"

                  onClick={() => {

                    if (navigator.clipboard?.writeText) {

                      navigator.clipboard

                        .writeText(reportMessage)

                        .then(() => {

                          setNotice("Summary copied to clipboard.");

                        })

                        .catch(() => {

                          setError(

                            "Could not copy the summary. Select and copy the text manually."

                          );

                        });

                    } else {

                      setError(

                        "Clipboard access is unavailable. Select and copy the summary manually."

                      );

                    }

                  }}

                >

                  Copy summary

                </button>

              </div>

            )}

          </section>

        )}



        <footer className="main-footer">

          <span>

            © {new Date().getFullYear()} Smart Education Arena

          </span>

          <span>Prototype dashboard · Local development</span>

        </footer>

      </main>

    </div>

  );

}