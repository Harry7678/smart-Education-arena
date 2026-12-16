from pathlib import Path
import re
import sys

app = Path("sea-frontend/src/App.jsx")
css = Path("sea-frontend/src/App.css")

source = app.read_text()
styles = css.read_text()

if "function LoginScreen(" in source:
    print("LoginScreen already exists. Stopping to protect your work.")
    sys.exit(1)

# Confirm all insertion points before changing anything.
required = [
    'const API = "";',
    "export default function App() {",
    'fetch(`${API}/health`)',
]

for item in required:
    if item not in source:
        print("Missing expected source section:", repr(item))
        sys.exit(1)

render_pattern = re.compile(
    r'(const pageTitle\s*=\s*navItems\.find\(\(item\)\s*=>\s*item\.id\s*===\s*page\)\?\.label\s*\|\|\s*"Overview";\s*)'
    r'return\s*\(\s*<div className="sea-app">',
    re.S,
)

if not render_pattern.search(source):
    print("Could not safely identify the dashboard render section.")
    sys.exit(1)

effect_pattern = re.compile(
    r'useEffect\(\(\)\s*=>\s*\{\s*loadData\(\);\s*'
    r'const timer = setInterval\(loadData, 15000\);\s*'
    r'return \(\) => clearInterval\(timer\);\s*'
    r'\}, \[loadData\]\);',
    re.S,
)

if len(effect_pattern.findall(source)) != 1:
    print("Could not safely identify the existing data-loading effect.")
    sys.exit(1)

# Backups.
backup_app = app.with_name("App.before-auth-build.jsx")
backup_css = css.with_name("App.before-auth-build.css")

if backup_app.exists():
    if backup_app.read_text() != source:
        print("STOP: Existing App backup differs from current App.jsx.")
        sys.exit(1)
    print("Existing App backup matches current App.jsx. Preserving it.")
else:
    backup_app.write_text(source)

if backup_css.exists():
    print("STOP: CSS backup already exists. Preserving all files.")
    sys.exit(1)

backup_css.write_text(styles)

# Replace existing API calls with cookie-aware requests.
source = source.replace("fetch(", "apiFetch(")

# Add API helper after API constant.
api_helper = '''

async function apiFetch(url, options = {}) {
  return fetch(url, {
    ...options,
    credentials: "include",
  });
}

'''

source = source.replace(
    'const API = "";',
    'const API = "";' + api_helper,
    1,
)

# Login and registration screen.
login_component = r'''

function LoginScreen({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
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
      const endpoint = mode === "login" ? "/auth/login" : "/auth/register";

      const payload = mode === "login"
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

      if (mode === "register") {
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
          <h1>{mode === "login" ? "Welcome back." : "Create your account."}</h1>
          <p>
            {mode === "login"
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

          <label htmlFor="sea-password">Password</label>
          <div className="sea-password-wrap">
            <input
              id="sea-password"
              type={showPassword ? "text" : "password"}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              minLength={8}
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

          <button className="sea-auth-submit" type="submit" disabled={busy}>
            {busy
              ? "Please wait..."
              : mode === "login"
                ? "Sign in to SEA"
                : "Submit registration"}
          </button>
        </form>

        <button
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
        </button>

        <div className="sea-auth-foot">
          <span>SECURE ACCESS</span>
          <span>·</span>
          <span>AUTHORIZED USERS ONLY</span>
        </div>
      </section>
    </main>
  );
}

'''

source = source.replace(
    "export default function App() {",
    login_component + "\nexport default function App() {",
    1,
)

# Authentication state inside App.
source = source.replace(
    "export default function App() {",
    '''export default function App() {

  const [currentUser, setCurrentUser] = useState(null);
  const [authChecking, setAuthChecking] = useState(true);

''',
    1,
)

# Check whether a valid session already exists.
auth_effect = '''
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

'''

source = source.replace(
    "  // Load records from the existing Python backend",
    auth_effect + "  // Load records from the existing Python backend",
    1,
)

# Only load protected school records after authentication.
source, effect_count = effect_pattern.subn(
    '''useEffect(() => {
    if (!currentUser) return;

    loadData();

    const timer = setInterval(loadData, 15000);

    return () => clearInterval(timer);
  }, [loadData, currentUser]);''',
    source,
    count=1,
)

if effect_count != 1:
    print("Could not safely update the data-loading effect.")
    backup_app.unlink(missing_ok=True)
    backup_css.unlink(missing_ok=True)
    sys.exit(1)

# Logout handler.
logout_handler = '''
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

'''

source = source.replace(
    "  const highNoise = useMemo(",
    logout_handler + "  const highNoise = useMemo(",
    1,
)

# Gate the existing dashboard without replacing its contents.
source, render_count = render_pattern.subn(
    '''const pageTitle =
    navItems.find((item) => item.id === page)?.label ||
    "Overview";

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

  return (
    <div className="sea-app">
      <div className="sea-session-bar">
        <span>
          Signed in as <strong>{currentUser.username}</strong>
          <small>{String(currentUser.role || "").replaceAll("_", " ")}</small>
        </span>
        <button type="button" onClick={handleLogout}>Sign out</button>
      </div>''',
    source,
    count=1,
)

if render_count != 1:
    print("Could not safely insert the authentication gate.")
    backup_app.unlink(missing_ok=True)
    backup_css.unlink(missing_ok=True)
    sys.exit(1)

# Premium authentication styling.
auth_css = '''

/* ---------- SEA AUTHENTICATION ---------- */

.sea-auth-page {
  min-height: 100vh;
  min-height: 100dvh;
  display: grid;
  place-items: center;
  padding: 28px 18px;
  background:
    radial-gradient(ellipse at 15% 10%, rgba(36, 88, 211, .16), transparent 38%),
    linear-gradient(145deg, #101d36 0%, #172b4d 54%, #101d36 100%);
  font-family: inherit;
}

.sea-auth-card {
  width: min(100%, 460px);
  padding: 38px;
  border: 1px solid rgba(217, 185, 120, .35);
  border-radius: 22px;
  background: #fff;
  box-shadow: 0 28px 90px rgba(0, 0, 0, .28);
}

.sea-auth-brand {
  display: flex;
  align-items: center;
  gap: 15px;
  padding-bottom: 27px;
  border-bottom: 1px solid #e8edf5;
}

.sea-auth-brand img {
  width: 66px;
  height: 72px;
  object-fit: contain;
}

.sea-auth-brand div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.sea-auth-brand span {
  color: #101d36;
  font-size: 16px;
  font-weight: 850;
  letter-spacing: 1.1px;
}

.sea-auth-brand strong {
  color: #56647b;
  font-size: 11px;
  letter-spacing: 1.5px;
}

.sea-auth-brand small {
  margin-top: 5px;
  color: #a17e3f;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 1.2px;
}

.sea-auth-heading {
  margin: 30px 0 24px;
}

.sea-auth-eyebrow {
  color: #a17e3f;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.8px;
}

.sea-auth-heading h1 {
  margin: 10px 0 8px;
  color: #101d36;
  font-size: 29px;
  letter-spacing: -1px;
}

.sea-auth-heading p {
  margin: 0;
  color: #75829a;
  font-size: 13px;
  line-height: 1.6;
}

.sea-auth-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sea-auth-form label {
  margin-top: 7px;
  color: #273650;
  font-size: 12px;
  font-weight: 750;
}

.sea-auth-form input {
  width: 100%;
  min-width: 0;
  box-sizing: border-box;
  padding: 13px 14px;
  border: 1px solid #dce3ed;
  border-radius: 9px;
  outline: none;
  color: #17243b;
  background: #fbfcfe;
  font: inherit;
  font-size: 13px;
}

.sea-auth-form input:focus {
  border-color: #2458d3;
  box-shadow: 0 0 0 3px rgba(36, 88, 211, .10);
}

.sea-password-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
}

.sea-password-toggle {
  flex: 0 0 auto;
  padding: 10px;
  border: 0;
  background: transparent;
  color: #2458d3;
  font-size: 12px;
  font-weight: 750;
  cursor: pointer;
}

.sea-auth-submit {
  margin-top: 16px;
  padding: 14px;
  border: 0;
  border-radius: 9px;
  background: #193f9c;
  color: white;
  font: inherit;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  transition: background .2s ease, transform .2s ease;
}

.sea-auth-submit:hover {
  background: #2458d3;
  transform: translateY(-1px);
}

.sea-auth-submit:disabled {
  opacity: .65;
  cursor: wait;
}

.sea-auth-switch {
  display: block;
  margin: 20px auto 0;
  border: 0;
  background: transparent;
  color: #2458d3;
  font: inherit;
  font-size: 12px;
  font-weight: 750;
  cursor: pointer;
}

.sea-auth-message,
.sea-auth-error {
  margin-bottom: 15px;
  padding: 12px;
  border-radius: 8px;
  font-size: 12px;
  line-height: 1.5;
}

.sea-auth-message {
  color: #126b4b;
  background: #eaf8f1;
}

.sea-auth-error {
  color: #a52e38;
  background: #fff0f0;
}

.sea-auth-foot {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin-top: 30px;
  color: #9aa5b6;
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 1px;
}

.sea-auth-loading {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: #101d36;
  color: white;
  text-align: center;
}

.sea-auth-loading img {
  width: 90px;
  height: 100px;
  object-fit: contain;
}

.sea-auth-loading h2 {
  font-size: 15px;
  letter-spacing: 2px;
}

.sea-auth-loading p {
  color: #c3ccdc;
  font-size: 12px;
}

.sea-session-bar {
  position: fixed;
  z-index: 1000;
  top: 10px;
  right: 16px;
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 8px 12px;
  border: 1px solid #e5eaf2;
  border-radius: 10px;
  background: rgba(255, 255, 255, .96);
  box-shadow: 0 4px 18px rgba(16, 29, 54, .08);
}

.sea-session-bar span {
  display: flex;
  flex-direction: column;
  gap: 2px;
  color: #17243b;
  font-size: 11px;
}

.sea-session-bar small {
  color: #8995aa;
  font-size: 9px;
  text-transform: capitalize;
}

.sea-session-bar button {
  padding: 7px 11px;
  border: 0;
  border-radius: 7px;
  background: #101d36;
  color: white;
  font-size: 11px;
  font-weight: 750;
  cursor: pointer;
}

@media (max-width: 520px) {
  .sea-auth-card {
    padding: 25px 20px;
  }

  .sea-session-bar {
    top: 5px;
    right: 5px;
    gap: 8px;
    padding: 6px;
  }
}

'''

# Write only after all transformations succeeded.
app.write_text(source)
css.write_text(styles + auth_css)

print("SUCCESS: SEA authentication frontend integrated.")
print("Backup:", backup_app)
print("Backup:", backup_css)
print("Login, registration, session check, cookie-aware API and logout added.")
print("Existing dashboard modules preserved.")
