import React, { useEffect, useMemo, useState } from "react";
import "./StudentDashboard.css";

async function request(path, options = {}) {
  const response = await fetch(path, { credentials: "include", ...options });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || data.message || "Could not load student information.");
  return data;
}

function initials(name = "") {
  return name.split(/\s+/).filter(Boolean).slice(0, 2).map(x => x[0]).join("").toUpperCase() || "S";
}
function pct(value) { return `${Math.max(0, Math.min(100, Number(value) || 0)).toFixed(0)}%`; }

export default function StudentDashboard({ currentUser, onLogout }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [section, setSection] = useState("Overview");
  const [mobileNav, setMobileNav] = useState(false);

  async function load() {
    setError("");
    try { setData(await request("/student/me/dashboard")); }
    catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }
  useEffect(() => { load(); }, []);

  const nav = [
    ["Overview","⌂"],["My Subjects","▦"],["Timetable","◷"],["Attendance","◉"],
    ["Grades & Results","▤"],["Examinations","▣"],["Assignments","✓"],
    ["Study Materials","▱"],["AI Practice","✧"],["Communication","✉"]
  ];
  const subjects = data?.subjects || [];
  const exams = data?.examinations || [];
  const lessons = data?.timetable?.entries || [];
  const average = useMemo(() => subjects.length ? subjects.reduce((n,s)=>n+(Number(s.average)||0),0)/subjects.length : 0,[subjects]);
  const greeting = new Date().getHours() < 12 ? "Good morning" : new Date().getHours() < 17 ? "Good afternoon" : "Good evening";
  const profile = data?.student || {};
  const cards = [
    {label:"My subjects",value:subjects.length,detail:"Subjects linked to your class",icon:"▦",tone:"blue"},
    {label:"Attendance",value:data?.attendance?.percentage == null ? "—" : pct(data.attendance.percentage),detail:"Attendance records",icon:"◉",tone:"green"},
    {label:"Academic average",value:subjects.length ? `${average.toFixed(1)}%` : "—",detail:"Based on available recorded marks",icon:"↗",tone:"violet"},
    {label:"Upcoming exams",value:exams.length,detail:"Published examinations",icon:"▣",tone:"orange"}
  ];

  function panelContent() {
    if (section === "My Subjects") return <section className="sd-grid sd-subjects">{subjects.map(s=><article className="sd-card sd-subject" key={s.id}><div className="sd-subject-icon">{(s.subject_name||"S").slice(0,1)}</div><div><h3>{s.subject_name}</h3><p>{s.subject_code || "SEA subject"}</p></div><div className="sd-subject-foot"><span>Academic progress</span><b>{s.average == null ? "Not yet recorded" : pct(s.average)}</b></div><div className="sd-progress"><i style={{width:s.average == null ? "0%" : pct(s.average)}}/></div></article>)}</section>;
    if (section === "Timetable") return <section className="sd-card"><h2>My class timetable</h2><p className="sd-muted">{data?.timetable?.published ? `Published timetable · ${data.timetable.academic_year || ""}` : "No published timetable is available yet."}</p><div className="sd-table-wrap"><table><thead><tr><th>Day</th><th>Period</th><th>Subject</th><th>Teacher</th><th>Room</th></tr></thead><tbody>{lessons.map((x,i)=><tr key={i}><td>{x.day || x.day_name || "—"}</td><td>{x.period_name || x.period || "—"}</td><td>{x.subject_name || x.subject || "—"}</td><td>{x.teacher_name || "—"}</td><td>{x.room || x.classroom || "—"}</td></tr>)}{!lessons.length&&<tr><td colSpan="5">No timetable entries found for your class.</td></tr>}</tbody></table></div></section>;
    if (section === "Examinations") return <section className="sd-card"><h2>Examination schedule</h2><div className="sd-list">{exams.map(x=><div className="sd-list-row" key={x.id}><span className="sd-date">{x.start_date ? new Date(x.start_date).toLocaleDateString(undefined,{day:"2-digit",month:"short"}) : "TBA"}</span><div><b>{x.exam_name}</b><small>{x.exam_type} · Term {x.term} · {x.academic_year}</small></div><span className="sd-status">{x.status}</span></div>)}{!exams.length&&<p className="sd-muted">No published examinations for your class yet.</p>}</div></section>;
    if (section === "Attendance") return <section className="sd-card"><h2>Attendance overview</h2><div className="sd-big-number">{data?.attendance?.percentage == null ? "Not available" : pct(data.attendance.percentage)}</div><p className="sd-muted">Attendance percentage will appear here when student-specific attendance records are available.</p></section>;
    if (section === "Grades & Results") return <section className="sd-card"><h2>Grades & results</h2><p className="sd-muted">Your academic results will appear here when marks are recorded and published to your student account.</p><div className="sd-empty">No published student results are available yet.</div></section>;
    if (section === "Assignments") return <section className="sd-card"><h2>Assignments</h2><div className="sd-empty">Your teachers' published assignments will appear here when the assignment workflow is connected.</div></section>;
    if (section === "Study Materials") return <section className="sd-card"><h2>Study materials</h2><div className="sd-empty">Learning resources shared with your class will appear here.</div></section>;
    if (section === "AI Practice") return <section className="sd-card"><h2>AI practice</h2><p>Personalised practice activities will be available when SEA's learning assistant is connected.</p></section>;
    if (section === "Communication") return <section className="sd-card"><h2>Communication</h2><div className="sd-empty">School and teacher announcements will appear here when published.</div></section>;
    return <div className="sd-content-grid">
      <section className="sd-card sd-wide"><div className="sd-card-heading"><div><span className="sd-eyebrow">ACADEMIC OVERVIEW</span><h2>My learning snapshot</h2></div><span className="sd-live">● LIVE PROFILE</span></div><div className="sd-stats">{cards.map(c=><article className={`sd-stat ${c.tone}`} key={c.label}><span className="sd-stat-icon">{c.icon}</span><small>{c.label}</small><strong>{c.value}</strong><p>{c.detail}</p></article>)}</div></section>
      <section className="sd-card"><div className="sd-card-heading"><div><span className="sd-eyebrow">LEARNING</span><h2>My subjects</h2></div><button className="sd-link" onClick={()=>setSection("My Subjects")}>View all →</button></div>{subjects.slice(0,5).map(s=><div className="sd-subject-line" key={s.id}><span className="sd-dot">{(s.subject_name||"S")[0]}</span><div><b>{s.subject_name}</b><small>{s.subject_code || "Subject"}</small></div><strong>{s.average == null ? "—" : pct(s.average)}</strong></div>)}{!subjects.length&&<p className="sd-muted">Your class subjects will appear here.</p>}</section>
      <section className="sd-card"><div className="sd-card-heading"><div><span className="sd-eyebrow">IMPORTANT DATES</span><h2>Upcoming examinations</h2></div><button className="sd-link" onClick={()=>setSection("Examinations")}>View schedule →</button></div>{exams.slice(0,4).map(e=><div className="sd-list-row" key={e.id}><span className="sd-date">{e.start_date ? new Date(e.start_date).toLocaleDateString(undefined,{day:"2-digit",month:"short"}) : "TBA"}</span><div><b>{e.exam_name}</b><small>{e.exam_type} · Term {e.term}</small></div></div>)}{!exams.length&&<p className="sd-muted">No upcoming examinations published.</p>}</section>
      <section className="sd-card sd-wide"><div className="sd-card-heading"><div><span className="sd-eyebrow">ACADEMIC PERFORMANCE</span><h2>Subject progress</h2></div><span className="sd-muted">Based on available records</span></div>{subjects.length ? <div className="sd-bars">{subjects.map((s,i)=><div className="sd-bar-row" key={s.id}><span>{s.subject_name}</span><div className="sd-bar"><i className={`bar-${i%5}`} style={{width:s.average == null ? "0%" : pct(s.average)}}/></div><b>{s.average == null ? "—" : pct(s.average)}</b></div>)}</div> : <div className="sd-empty">Your progress chart will populate as verified academic results become available.</div>}</section>
    </div>;
  }

  return <div className="sd-shell">
    <aside className={`sd-sidebar ${mobileNav?"open":""}`}>
      <div className="sd-brand"><img src="/kinango-badge.png" alt="School badge"/><div><b>SMART EDUCATION</b><small>ARENA · STUDENT</small></div><button className="sd-close" onClick={()=>setMobileNav(false)}>×</button></div>
      <div className="sd-profile"><div className="sd-avatar">{initials(profile.full_name)}</div><div><b>{profile.full_name || currentUser.username}</b><small>{profile.admission_number || currentUser.username}</small></div></div>
      <span className="sd-nav-label">STUDENT MENU</span>
      {nav.map(([label,icon])=><button key={label} className={`sd-nav-item ${section===label?"active":""}`} onClick={()=>{setSection(label);setMobileNav(false);}}><span>{icon}</span>{label}</button>)}
      <div className="sd-sidebar-bottom"><span>SMART EDUCATION ARENA</span><small>Learn · Grow · Excel</small><button onClick={onLogout}>↪ Sign out</button></div>
    </aside>
    <main className="sd-main">
      <header className="sd-topbar"><button className="sd-menu" onClick={()=>setMobileNav(!mobileNav)}>☰</button><div><span>Student Portal</span><small> / {section}</small></div><div className="sd-top-actions"><span className="sd-secure">● Secure session</span><button onClick={load} title="Refresh dashboard">↻</button><div className="sd-top-avatar">{initials(profile.full_name)}</div></div></header>
      <div className="sd-page">
        {loading ? <div className="sd-loading">Preparing your learning space…</div> : <>
          {error&&<div className="sd-error">{error}<button onClick={load}>Retry</button></div>}
          {section==="Overview"&&<section className="sd-welcome"><div><span className="sd-eyebrow">SMART EDUCATION ARENA</span><h1>{greeting}, {profile.full_name?.split(" ")[0] || "Student"}! <span>✦</span></h1><p>Your learning journey, organised in one place. Keep showing up, keep growing.</p><div className="sd-welcome-meta"><span>▣ {profile.class_name || "Class not assigned"}</span><span>◉ {profile.admission_number || currentUser.username}</span></div></div><div className="sd-welcome-art">✦<small>LEARN WITH PURPOSE</small></div></section>}
          <div className="sd-section-title"><div><span className="sd-eyebrow">YOUR WORKSPACE</span><h2>{section==="Overview"?"Your dashboard":section}</h2></div><span className="sd-date-today">{new Date().toLocaleDateString(undefined,{weekday:"long",day:"numeric",month:"long"})}</span></div>
          {panelContent()}
        </>}
      </div>
      <footer className="sd-footer">© {new Date().getFullYear()} Smart Education Arena <span>Kinango Boys Senior School</span></footer>
    </main>
  </div>;
}
