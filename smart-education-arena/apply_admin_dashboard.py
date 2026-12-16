from pathlib import Path
import re
import shutil

app_path = Path("sea-frontend/src/App.jsx")
css_path = Path("sea-frontend/src/App.css")

app = app_path.read_text()
css = css_path.read_text()

# Preserve original files.
for path in (app_path, css_path):
    backup = path.with_name(path.name + ".before-admin-dashboard")
    if not backup.exists():
        shutil.copy2(path, backup)

def require(condition, message):
    if not condition:
        raise SystemExit("PATCH STOPPED: " + message)

# Role check.
require('const [currentUser, setCurrentUser] = useState(null);' in app,
        "currentUser state was not found.")

if 'const isSystemAdmin = currentUser?.role === "system_admin";' not in app:
    app = app.replace(
        'const [currentUser, setCurrentUser] = useState(null);',
        'const [currentUser, setCurrentUser] = useState(null);\n'
        '  const isSystemAdmin = currentUser?.role === "system_admin";',
        1
    )

# Give the system administrator a distinct CSS scope.
require('<div className="sea-app">' in app, "SEA root container not found.")
app = app.replace(
    '<div className="sea-app">',
    '<div className={`sea-app ${isSystemAdmin ? "sea-admin-app" : ""}`}>',
    1
)

# Administrator profile card.
profile_anchor = '        <div className="brand">'
require(profile_anchor in app, "Sidebar profile insertion point not found.")

if "admin-profile-card" not in app:
    profile = """        {isSystemAdmin && (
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

"""
    app = app.replace(profile_anchor, profile + profile_anchor, 1)

# Sidebar section title.
app = re.sub(
    r'<div className="school-label">\s*SCHOOL MANAGEMENT\s*</div>',
    '<div className="school-label">{isSystemAdmin ? "ADMINISTRATION" : "SCHOOL MANAGEMENT"}</div>',
    app,
    count=1
)

# Administrator header.
app = app.replace(
    '<h1>{pageTitle}</h1>',
    '<h1>{isSystemAdmin && page === "overview" ? "Management Dashboard" : pageTitle}</h1>',
    1
)

app = app.replace(
    "Your school's operations at a glance.",
        """{isSystemAdmin && page === "overview" ? "School administration overview." : "Your school's operations at a glance."}""",
    1
)

# Add administrator-only User Management navigation.
nav_end = '          ))}\n\n        </nav>'
require(nav_end in app, "Sidebar navigation end not found.")

user_nav = """          {isSystemAdmin && (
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

"""
app = app.replace(nav_end, '          ))}\n\n' + user_nav + '        </nav>', 1)

# Page title for the new admin-only page.
page_title_pattern = r'const pageTitle\s*=\s*navItems\.find\(\(item\) => item\.id === page\)\?\.label\s*\|\|\s*"Overview";'
if re.search(page_title_pattern, app):
    app = re.sub(
        page_title_pattern,
        'const pageTitle = page === "user-management" ? "User management" : '
        '(navItems.find((item) => item.id === page)?.label || "Overview");',
        app,
        count=1
    )

# Create the administrator overview component.
admin_component = r'''
function AdminOverview({
  teachers, attendance, noise, highNoise, marks,
  appraisals, openIncidents, averageMark, backendOnline, setPage
}) {
  const shortcuts = [
    { id: "user-management", label: "User management", detail: "Approve accounts" },
    ...navItems.filter((item) => item.id !== "overview")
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
        <img
          className="admin-school-hero-image"
          src="/kinango-school-hero.webp"
          alt="Kinango Boys Senior School"
        />
        <div className="admin-school-hero-shade" />
        <div className="admin-school-hero-content">
          <div className="admin-school-mark">
            <img src="/kinango-badge.png" alt="Kinango Boys Senior School badge" />
          </div>
          <div className="admin-school-hero-text">
            <span className="admin-hero-eyebrow">SMART EDUCATION ARENA</span>
            <h2>KINANGO BOYS SENIOR SCHOOL</h2>
            <p>Management System <span>·</span> Secure Portal <span>·</span> ADMIN</p>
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
          <strong>ADMINISTRATION OVERVIEW</strong>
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
        System administrator workspace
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

  async function loadPending() {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/auth/pending", { credentials: "include" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not load pending accounts.");
      setUsers(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || "Could not load pending accounts.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadPending();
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

'''

if "function AdminOverview({" not in app:
    require("export default function App()" in app, "App component declaration not found.")
    app = app.replace("export default function App()", admin_component + "export default function App()", 1)

# Add admin user-management page before the overview content.
admin_page_anchor = '        {/* OVERVIEW */}'
require(admin_page_anchor in app, "Overview render anchor not found.")
if 'page === "user-management" && isSystemAdmin' not in app:
    app = app.replace(
        admin_page_anchor,
        '        {page === "user-management" && isSystemAdmin && <AdminUserManagement />}\n\n'
        + admin_page_anchor,
        1
    )

# Keep the old overview for all other roles; use the new one only for system_admin.
overview_open = re.search(r'\{page === "overview" && \(\s*<>', app)
require(overview_open is not None, "Overview fragment opening not found.")

overview_props = '''<AdminOverview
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
          />'''

replacement_open = '''{page === "overview" && (
          <>
            {isSystemAdmin ? (
              ''' + overview_props + '''
            ) : (
              <div className="legacy-overview">'''
app = app[:overview_open.start()] + replacement_open + app[overview_open.end():]

# Close the non-admin wrapper at the end of the overview fragment.
teachers_marker = '        {/* TEACHERS */}'
teachers_pos = app.find(teachers_marker)
require(teachers_pos > 0, "Teachers module marker not found.")
overview_region = app[:teachers_pos]
last_fragment = overview_region.rfind("</>")
require(last_fragment > overview_open.start(), "Overview fragment closing not found.")
app = app[:last_fragment] + "</div>\n          " + app[last_fragment:]

# Finish the overview condition after its fragment.
closing = app.find(teachers_marker)
before = app[:closing]
# The original overview ends with the fragment then the page condition.
before = re.sub(r'</>\s*\)\}\s*$', '</>\n          )\n        )}', before)
app = before + app[closing:]

# Add admin-only styling.
admin_css = r"""

/* ===== SEA SYSTEM ADMINISTRATOR CONTROL CENTRE ===== */
.sea-admin-app {
  --admin-navy: #202b3d;
  background: #eef2f8;
}
.sea-admin-app .sea-session-bar {
  min-height: 58px;
  background: #202b3d;
  color: #f7f9fc;
  border-bottom: 1px solid rgba(255,255,255,.08);
  box-shadow: 0 3px 12px rgba(15,23,42,.16);
}
.sea-admin-app .sea-session-bar small { color: #b9c5d5; }
.sea-admin-app .sea-session-bar button {
  background: #c51e4b; color: #fff; border: 0; border-radius: 10px;
  padding: 10px 20px; font-weight: 800; letter-spacing: .04em;
}
.sea-admin-app > .sidebar {
  background: #303946; color: #e8edf5; width: 264px; min-width: 264px;
  border-right: 0; box-shadow: 5px 0 22px rgba(15,23,42,.12);
}
.sea-admin-app .school-brand { padding-bottom: 18px; border-bottom: 1px solid rgba(255,255,255,.12); }
.sea-admin-app .school-badge-frame { width: 74px; height: 82px; border-radius: 16px; }
.sea-admin-app .school-brand-name h2 { color: #fff; letter-spacing: .08em; }
.sea-admin-app .school-brand-name p,
.sea-admin-app .sea-brand-label,
.sea-admin-app .school-motto { color: #c6d0df; }
.sea-admin-app .admin-profile-card {
  display: flex; align-items: center; gap: 12px; padding: 17px 16px;
  margin: 0 0 16px; border-bottom: 1px solid rgba(255,255,255,.12);
}
.sea-admin-app .admin-avatar {
  width: 44px; height: 44px; flex: 0 0 44px; display: grid; place-items: center;
  border-radius: 50%; color: #fff; background: linear-gradient(145deg,#66758a,#182338);
  border: 2px solid rgba(255,255,255,.65); font-size: 19px; font-weight: 800;
}
.sea-admin-app .admin-profile-copy { display: flex; min-width: 0; flex-direction: column; gap: 3px; }
.sea-admin-app .admin-profile-copy span { color: #aebbd0; font-size: 9px; font-weight: 800; letter-spacing: .09em; }
.sea-admin-app .admin-profile-copy strong { color: #fff; font-size: 13px; overflow: hidden; text-overflow: ellipsis; }
.sea-admin-app .admin-profile-copy small { color: #bdc8d8; font-size: 11px; }
.sea-admin-app .school-label { color: #aebbd0; letter-spacing: .12em; font-size: 10px; font-weight: 800; }
.sea-admin-app .navigation { gap: 5px; }
.sea-admin-app .nav-link { min-height: 42px; color: #d4dce8; border-radius: 8px; font-size: 13px; padding: 10px 12px; }
.sea-admin-app .nav-link:hover { background: rgba(255,255,255,.08); color: #fff; }
.sea-admin-app .nav-link.active { color: #fff; background: #087cf5; box-shadow: 0 5px 13px rgba(0,100,230,.25); }
.sea-admin-app .sidebar-status strong { color: #f5f7fb; }
.sea-admin-app .sidebar-status span:not(.status-dot),
.sea-admin-app .sidebar-footer { color: #aebbd0; }
.sea-admin-app > .main-area { background: #eef2f8; padding: 0 28px 28px; gap: 22px; }
.sea-admin-app .topbar {
  background: #fff; margin: 0 -28px; padding: 20px 30px;
  border-bottom: 1px solid #e1e7f0; box-shadow: 0 2px 6px rgba(20,35,60,.04);
}
.sea-admin-app .topbar h1 { color: #17243b; font-size: 21px; font-weight: 800; }
.sea-admin-app .topbar .breadcrumb { color: #73819a; font-size: 10px; letter-spacing: .12em; font-weight: 800; }
.sea-admin-app .topbar p { color: #77859b; font-size: 11px; text-transform: uppercase; letter-spacing: .08em; }
.sea-admin-app .connection-pill.connected { background: #dcfce9; color: #16854a; border: 1px solid #c3f0d3; }

.sea-admin-app .admin-overview { display: flex; flex-direction: column; gap: 24px; }
.sea-admin-app .admin-school-hero {
  position: relative; min-height: 146px; overflow: hidden; isolation: isolate;
  border-radius: 18px; background: linear-gradient(115deg,#173b9a,#2868ed 70%,#4787f7);
  box-shadow: 0 10px 24px rgba(35,82,170,.18);
}
.sea-admin-app .admin-school-hero-image {
  position: absolute; inset: 0; width: 100%; height: 100%;
  object-fit: cover; object-position: center 48%; opacity: .33; z-index: -2;
}
.sea-admin-app .admin-school-hero-shade {
  position: absolute; inset: 0; z-index: -1;
  background: linear-gradient(90deg,rgba(24,58,150,.98),rgba(36,91,207,.86) 58%,rgba(42,105,226,.65));
}
.sea-admin-app .admin-school-hero-content {
  min-height: 146px; display: flex; align-items: center; gap: 18px; padding: 22px 26px; color: #fff;
}
.sea-admin-app .admin-school-mark {
  width: 72px; height: 78px; flex: 0 0 72px; padding: 5px;
  border-radius: 15px; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.38);
}
.sea-admin-app .admin-school-mark img { width: 100%; height: 100%; object-fit: contain; border-radius: 10px; background: #fff; }
.sea-admin-app .admin-school-hero-text { flex: 1; min-width: 0; }
.sea-admin-app .admin-hero-eyebrow { font-size: 10px; letter-spacing: .15em; font-weight: 800; color: #d7e5ff; }
.sea-admin-app .admin-school-hero h2 { margin: 7px 0 8px; color: #fff; font-size: clamp(20px,2.3vw,31px); font-weight: 900; line-height: 1.15; }
.sea-admin-app .admin-school-hero p { margin: 0; color: #e1eaff; font-size: 12px; }
.sea-admin-app .admin-school-hero p span { padding: 0 7px; opacity: .7; }
.sea-admin-app .admin-hero-live { display: flex; flex-direction: column; align-items: flex-end; gap: 8px; color: #e9f1ff; font-size: 10px; font-weight: 800; letter-spacing: .08em; white-space: nowrap; }
.sea-admin-app .admin-hero-live small { color: #d4e2ff; font-size: 10px; font-weight: 500; letter-spacing: 0; }

.sea-admin-app .admin-section { display: flex; flex-direction: column; gap: 12px; }
.sea-admin-app .admin-section-heading { display: flex; align-items: center; gap: 10px; color: #2863d8; font-size: 10px; letter-spacing: .13em; }
.sea-admin-app .admin-section-dot { width: 9px; height: 9px; border-radius: 50%; background: #2d69e8; box-shadow: 0 0 0 4px #dce8ff; }
.sea-admin-app .admin-section-rule { flex: 1; height: 1px; background: #d7dfeb; }
.sea-admin-app .admin-stat-grid { display: grid; grid-template-columns: repeat(4,minmax(0,1fr)); gap: 16px; }
.sea-admin-app .admin-stat-card {
  display: flex; min-width: 0; min-height: 158px; flex-direction: column; justify-content: space-between;
  padding: 20px 22px 0; border: 0; border-radius: 16px; color: #fff; text-align: left;
  overflow: hidden; box-shadow: 0 5px 13px rgba(20,35,60,.13); cursor: pointer;
  transition: transform .18s ease, box-shadow .18s ease;
}
.sea-admin-app .admin-stat-card:hover { transform: translateY(-3px); box-shadow: 0 11px 22px rgba(20,35,60,.18); }
.sea-admin-app .admin-stat-card.blue { background: linear-gradient(135deg,#064c75,#0c9bd0); }
.sea-admin-app .admin-stat-card.green { background: linear-gradient(135deg,#075b38,#18a65b); }
.sea-admin-app .admin-stat-card.pink { background: linear-gradient(135deg,#73114f,#d72b86); }
.sea-admin-app .admin-stat-card.red { background: linear-gradient(135deg,#79152c,#d51d48); }
.sea-admin-app .admin-stat-card.purple { background: linear-gradient(135deg,#3c167d,#7944d4); }
.sea-admin-app .admin-stat-card.violet { background: linear-gradient(135deg,#25146b,#6251d8); }
.sea-admin-app .admin-stat-card.indigo { background: linear-gradient(135deg,#182f83,#4b54d5); }
.sea-admin-app .admin-stat-card.orange { background: linear-gradient(135deg,#7a3109,#df6b18); }
.sea-admin-app .admin-stat-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; font-size: 11px; font-weight: 800; text-transform: uppercase; }
.sea-admin-app .admin-stat-top small { padding: 4px 6px; border-radius: 5px; background: rgba(255,255,255,.15); font-size: 8px; }
.sea-admin-app .admin-stat-card > strong { font-size: 34px; font-weight: 900; line-height: 1.1; }
.sea-admin-app .admin-stat-footer { display: flex; justify-content: space-between; gap: 8px; margin: 14px -22px 0; padding: 12px 22px; background: rgba(0,0,0,.13); font-size: 10px; font-weight: 700; }
.sea-admin-app .admin-stat-footer span { font-size: 15px; }

.sea-admin-app .admin-shortcuts-panel { overflow: hidden; background: #fff; border: 1px solid #e0e6ef; border-radius: 16px; box-shadow: 0 3px 12px rgba(20,35,60,.05); }
.sea-admin-app .admin-shortcuts-heading { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 16px 20px; border-bottom: 1px solid #e7ecf3; }
.sea-admin-app .admin-shortcuts-heading h3 { margin: 0; color: #17243b; font-size: 15px; }
.sea-admin-app .admin-shortcuts-heading p { margin: 4px 0 0; color: #77859b; font-size: 11px; }
.sea-admin-app .admin-shortcut-count { padding: 7px 11px; border-radius: 20px; color: #2863d8; background: #edf3ff; font-size: 9px; font-weight: 800; white-space: nowrap; }
.sea-admin-app .admin-shortcuts-grid { display: grid; grid-template-columns: repeat(4,minmax(0,1fr)); }
.sea-admin-app .admin-shortcut {
  display: flex; min-width: 0; min-height: 126px; flex-direction: column; align-items: center; justify-content: center;
  gap: 8px; padding: 14px 10px; background: #fff; border: 0; border-right: 1px solid #edf0f5;
  border-bottom: 1px solid #edf0f5; cursor: pointer; transition: background .15s ease,transform .15s ease;
}
.sea-admin-app .admin-shortcut:hover { background: #f7f9fd; transform: translateY(-2px); }
.sea-admin-app .admin-shortcut-icon { width: 46px; height: 46px; display: grid; place-items: center; border-radius: 14px; color: #2863d8; background: #edf3ff; }
.sea-admin-app .admin-shortcut-1 .admin-shortcut-icon { color: #7c3aed; background: #f3edff; }
.sea-admin-app .admin-shortcut-2 .admin-shortcut-icon { color: #078b68; background: #e9faf4; }
.sea-admin-app .admin-shortcut-3 .admin-shortcut-icon { color: #b45309; background: #fff6e5; }
.sea-admin-app .admin-shortcut-4 .admin-shortcut-icon { color: #087aa8; background: #eaf7fc; }
.sea-admin-app .admin-shortcut-5 .admin-shortcut-icon { color: #c0265b; background: #fff0f4; }
.sea-admin-app .admin-shortcut-6 .admin-shortcut-icon { color: #4f46e5; background: #efefff; }
.sea-admin-app .admin-shortcut strong { color: #17243b; font-size: 11px; text-align: center; }
.sea-admin-app .admin-shortcut small { color: #77859b; font-size: 10px; }
.sea-admin-app .admin-system-footer { display: flex; align-items: center; gap: 8px; color: #718099; font-size: 11px; padding: 2px 0 8px; }
.sea-admin-app .admin-users-page { display: flex; flex-direction: column; gap: 12px; }
.sea-admin-app .admin-users-empty { padding: 28px; text-align: center; color: #718099; font-size: 13px; }
.sea-admin-app .admin-users-list { display: flex; flex-direction: column; }
.sea-admin-app .admin-user-row { display: flex; align-items: center; gap: 14px; padding: 16px 20px; border-bottom: 1px solid #edf0f5; }
.sea-admin-app .admin-user-details { display: flex; flex: 1; min-width: 0; flex-direction: column; gap: 4px; }
.sea-admin-app .admin-user-details strong { color: #17243b; font-size: 13px; }
.sea-admin-app .admin-user-details span { color: #52627a; font-size: 12px; overflow-wrap: anywhere; }
.sea-admin-app .admin-user-details small { color: #8490a3; font-size: 10px; }
.sea-admin-app .admin-user-row select { max-width: 190px; padding: 9px; border: 1px solid #dbe2ec; border-radius: 8px; background: #fff; color: #27364d; text-transform: capitalize; }

@media (max-width: 900px) {
  .sea-admin-app .admin-stat-grid { grid-template-columns: repeat(2,minmax(0,1fr)); }
  .sea-admin-app .admin-school-hero-content { flex-wrap: wrap; }
  .sea-admin-app .admin-hero-live { align-items: flex-start; margin-left: 90px; }
  .sea-admin-app .admin-shortcuts-grid { grid-template-columns: repeat(3,minmax(0,1fr)); }
}
@media (max-width: 600px) {
  .sea-admin-app > .main-area { padding: 0 12px 18px; }
  .sea-admin-app .topbar { margin: 0 -12px; padding: 16px 14px; }
  .sea-admin-app .admin-school-hero-content { gap: 12px; padding: 18px; }
  .sea-admin-app .admin-school-mark { width: 54px; height: 60px; flex-basis: 54px; }
  .sea-admin-app .admin-school-hero h2 { font-size: 18px; }
  .sea-admin-app .admin-hero-live { margin-left: 0; }
  .sea-admin-app .admin-shortcuts-grid { grid-template-columns: repeat(2,minmax(0,1fr)); }
  .sea-admin-app .admin-shortcut { min-height: 112px; }
  .sea-admin-app .admin-user-row { align-items: stretch; flex-direction: column; }
  .sea-admin-app .admin-user-row select { max-width: none; width: 100%; }
}
"""

if "SEA SYSTEM ADMINISTRATOR CONTROL CENTRE" not in css:
    css += "\n" + admin_css

app_path.write_text(app)
css_path.write_text(css)

print("SUCCESS: Admin dashboard and account approval interface patched.")
print("Backups: App.jsx.before-admin-dashboard and App.css.before-admin-dashboard")
