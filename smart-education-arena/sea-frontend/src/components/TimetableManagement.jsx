import { useEffect, useMemo, useState } from "react";
import {
  CalendarDays,
  Users,
  GraduationCap,
  Download,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Clock3,
} from "lucide-react";
import "./TimetableManagement.css";

const API_BASE = import.meta.env.VITE_API_URL || "";

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];

export default function TimetableManagement() {
  const [timetable, setTimetable] = useState(null);
  const [timetableId, setTimetableId] = useState(null);
  const [view, setView] = useState("class");
  const [selectedClass, setSelectedClass] = useState("");
  const [selectedTeacher, setSelectedTeacher] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadTimetable() {
    setLoading(true);
    setError("");

    try {
      // Retrieve saved timetable records.
      const listResponse = await fetch(`${API_BASE}/timetable`);

      if (!listResponse.ok) {
        throw new Error(
          `Could not retrieve saved timetables. Server returned ${listResponse.status}.`
        );
      }

      const schedules = await listResponse.json();

      if (!Array.isArray(schedules)) {
        throw new Error("The timetable server returned an invalid response.");
      }

      // The backend orders records newest first.
      if (schedules.length === 0) {
        setTimetable(null);
        setTimetableId(null);
        return;
      }

      const latestTimetable = schedules[0];

      // Load the complete newest timetable.
      const response = await fetch(
        `${API_BASE}/timetable/${latestTimetable.id}`
      );

      if (!response.ok) {
        throw new Error(
          `Could not load timetable. Server returned ${response.status}.`
        );
      }

      const data = await response.json();

      setTimetable(data);
      setTimetableId(data.id);

      if (data.classes?.length) {
        setSelectedClass((previous) => {
          const exists = data.classes.some(
            (item) => String(item.class_id) === previous
          );

          return exists
            ? previous
            : String(data.classes[0].class_id);
        });
      }

      const teachers = [
        ...new Map(
          (data.entries || [])
            .filter((entry) => entry.teacher_id != null)
            .map((entry) => [
              String(entry.teacher_id),
              {
                id: entry.teacher_id,
                name: entry.teacher_name,
              },
            ])
        ).values(),
      ].sort((a, b) => a.name.localeCompare(b.name));

      if (teachers.length) {
        setSelectedTeacher((previous) => {
          const exists = teachers.some(
            (teacher) => String(teacher.id) === previous
          );

          return exists
            ? previous
            : String(teachers[0].id);
        });
      }
    } catch (err) {
      setError(err.message || "Unable to load timetable.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTimetable();
    // Load the existing saved timetable once when this page opens.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const classes = timetable?.classes || [];
  const entries = timetable?.entries || [];

  const teachers = useMemo(() => {
    const uniqueTeachers = new Map();

    entries.forEach((entry) => {
      if (entry.teacher_id != null) {
        uniqueTeachers.set(String(entry.teacher_id), {
          id: entry.teacher_id,
          name: entry.teacher_name,
        });
      }
    });

    return [...uniqueTeachers.values()].sort((a, b) =>
      a.name.localeCompare(b.name)
    );
  }, [entries]);

  const activeClass = classes.find(
    (item) => String(item.class_id) === selectedClass
  );

  const activeTeacher = teachers.find(
    (item) => String(item.id) === selectedTeacher
  );

  const visibleEntries = useMemo(() => {
    if (view === "class") {
      return entries.filter(
        (entry) => String(entry.class_id) === selectedClass
      );
    }

    return entries.filter(
      (entry) => String(entry.teacher_id) === selectedTeacher
    );
  }, [entries, view, selectedClass, selectedTeacher]);

  const scheduleMap = useMemo(() => {
    const map = new Map();

    visibleEntries.forEach((entry) => {
      map.set(`${entry.day_index}-${entry.period_index}`, entry);
    });

    return map;
  }, [visibleEntries]);

  const periods = useMemo(() => {
    const unique = new Map();

    entries.forEach((entry) => {
      unique.set(entry.period_index, {
        index: entry.period_index,
        period: entry.period,
        start: entry.start,
        end: entry.end,
      });
    });

    return [...unique.values()].sort((a, b) => a.index - b.index);
  }, [entries]);

  const pdfUrl =
    view === "class" && activeClass && timetableId
      ? `${API_BASE}/timetable/${timetableId}/class/${activeClass.class_id}/pdf`
      : view === "teacher" && activeTeacher && timetableId
        ? `${API_BASE}/timetable/${timetableId}/teacher/${activeTeacher.id}/pdf`
        : null;

  if (loading) {
    return (
      <section className="sea-timetable">
        <div className="sea-timetable-loading">
          <RefreshCw className="sea-spin" size={24} />
          <p>Loading your saved timetable...</p>
        </div>
      </section>
    );
  }

  if (error) {
    return (
      <section className="sea-timetable">
        <div className="sea-timetable-error">
          <AlertCircle size={24} />
          <div>
            <h3>Timetable could not be loaded</h3>
            <p>{error}</p>
            <button onClick={loadTimetable} className="sea-timetable-button">
              <RefreshCw size={16} />
              Try again
            </button>
          </div>
        </div>
      </section>
    );
  }

  if (!timetable) {
    return (
      <section className="sea-timetable">
        <div className="sea-timetable-error">
          <CalendarDays size={24} />
          <div>
            <h3>No saved timetable available</h3>
            <p>
              There is currently no generated timetable available
              for academic management review.
            </p>
            <button
              onClick={loadTimetable}
              className="sea-timetable-button"
            >
              <RefreshCw size={16} />
              Check again
            </button>
          </div>
        </div>
      </section>
    );
  }

  const validation = timetable.validation || {};
  const isValid = validation.valid === true;

  return (
    <section className="sea-timetable">
      <header className="sea-timetable-header">
        <div>
          <div className="sea-timetable-eyebrow">
            <CalendarDays size={16} />
            ACADEMIC PLANNING
          </div>
          <h1>Timetable Management</h1>
          <p>
            View class schedules, teacher schedules and download timetable
            documents.
          </p>
        </div>

        <button
          onClick={loadTimetable}
          className="sea-timetable-button sea-timetable-refresh"
          title="Refresh timetable"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </header>

      <div className="sea-timetable-stats">
        <article className="sea-timetable-stat">
          <div className="sea-timetable-stat-icon">
            <GraduationCap size={20} />
          </div>
          <div>
            <span>Classes</span>
            <strong>{classes.length}</strong>
          </div>
        </article>

        <article className="sea-timetable-stat">
          <div className="sea-timetable-stat-icon">
            <Users size={20} />
          </div>
          <div>
            <span>Teachers</span>
            <strong>{teachers.length}</strong>
          </div>
        </article>

        <article className="sea-timetable-stat">
          <div className="sea-timetable-stat-icon">
            <Clock3 size={20} />
          </div>
          <div>
            <span>Weekly Lessons</span>
            <strong>{validation.total_lessons ?? entries.length}</strong>
          </div>
        </article>

        <article className="sea-timetable-stat">
          <div className="sea-timetable-stat-icon">
            {isValid ? (
              <CheckCircle2 size={20} />
            ) : (
              <AlertCircle size={20} />
            )}
          </div>
          <div>
            <span>Validation</span>
            <strong>{isValid ? "Passed" : "Review"}</strong>
          </div>
        </article>
      </div>

      <div className="sea-timetable-status">
        <div>
          <span className="sea-timetable-status-label">Timetable status</span>
          <strong className="sea-timetable-draft">
            {timetable.status || "DRAFT"}
          </strong>
        </div>
        <div>
          <span className="sea-timetable-status-label">Academic year</span>
          <strong>{timetable.academic_year || "—"}</strong>
        </div>
        <div>
          <span className="sea-timetable-status-label">Solver</span>
          <strong>{timetable.solver_status || "—"}</strong>
        </div>
        <div>
          <span className="sea-timetable-status-label">Class clashes</span>
          <strong>{validation.class_clashes ?? "—"}</strong>
        </div>
        <div>
          <span className="sea-timetable-status-label">Teacher clashes</span>
          <strong>{validation.teacher_clashes ?? "—"}</strong>
        </div>
      </div>

      {validation.errors?.length > 0 && (
        <div className="sea-timetable-validation-error">
          <AlertCircle size={18} />
          <div>
            <strong>Validation needs attention</strong>
            <ul>
              {validation.errors.map((item, index) => (
                <li key={index}>{String(item)}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      <div className="sea-timetable-toolbar">
        <div className="sea-timetable-tabs">
          <button
            className={view === "class" ? "active" : ""}
            onClick={() => setView("class")}
          >
            <GraduationCap size={16} />
            Class Timetable
          </button>
          <button
            className={view === "teacher" ? "active" : ""}
            onClick={() => setView("teacher")}
          >
            <Users size={16} />
            Teacher Timetable
          </button>
        </div>

        <div className="sea-timetable-controls">
          {view === "class" ? (
            <select
              value={selectedClass}
              onChange={(event) => setSelectedClass(event.target.value)}
              aria-label="Select class"
            >
              {classes.map((item) => (
                <option key={item.class_id} value={item.class_id}>
                  {item.class_name}
                </option>
              ))}
            </select>
          ) : (
            <select
              value={selectedTeacher}
              onChange={(event) => setSelectedTeacher(event.target.value)}
              aria-label="Select teacher"
            >
              {teachers.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </select>
          )}

          {pdfUrl && (
            <a
              className="sea-timetable-button sea-timetable-download"
              href={pdfUrl}
              target="_blank"
              rel="noreferrer"
            >
              <Download size={16} />
              Download PDF
            </a>
          )}
        </div>
      </div>

      <div className="sea-timetable-table-wrap">
        <table className="sea-timetable-table">
          <thead>
            <tr>
              <th className="sea-timetable-period-heading">Period</th>
              {DAYS.map((day) => (
                <th key={day}>{day}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {periods.map((period) => (
              <tr key={period.index}>
                <th className="sea-timetable-period-cell">
                  <strong>{period.period}</strong>
                  <span>
                    {period.start}–{period.end}
                  </span>
                </th>

                {DAYS.map((day, dayIndex) => {
                  const entry = scheduleMap.get(
                    `${dayIndex}-${period.index}`
                  );

                  return (
                    <td key={`${day}-${period.index}`}>
                      {entry ? (
                        <div className="sea-timetable-lesson">
                          <strong>{entry.subject_name}</strong>
                          <span>{entry.teacher_name}</span>
                        </div>
                      ) : (
                        <span className="sea-timetable-empty">—</span>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <footer className="sea-timetable-footer">
        <span>
          Showing {view === "class" ? activeClass?.class_name : activeTeacher?.name}
        </span>
        <span>
          {visibleEntries.length} scheduled lessons
        </span>
      </footer>
    </section>
  );
}
