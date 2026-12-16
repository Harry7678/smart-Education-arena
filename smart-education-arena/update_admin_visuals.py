from pathlib import Path
import shutil

app_path = Path("sea-frontend/src/App.jsx")
css_path = Path("sea-frontend/src/App.css")

app = app_path.read_text()
css = css_path.read_text()

marker = "/* SEA ADMIN GLITTER AND SCHOOL PHOTO UPDATE */"

if marker in css:
    print("Design update already exists. No duplicate CSS added.")
    raise SystemExit(0)

# Back up both files before editing
shutil.copy2(app_path, Path("sea-frontend/src/App.jsx.before-school-visual-update"))
shutil.copy2(css_path, Path("sea-frontend/src/App.css.before-school-visual-update"))

old_image = '''        <img
          className="admin-school-hero-image"
          src="/kinango-school-hero.webp"
          alt="Kinango Boys Senior School"
        />
        <div className="admin-school-hero-shade" />
'''

if app.count(old_image) != 1:
    raise SystemExit("Could not safely locate the school image in the top banner. No changes applied.")

# Remove photograph from the top banner
app = app.replace(old_image, "", 1)

# Preserve the school identity and include the school motto
old_branding = '<p>Management System <span>·</span> Secure Portal <span>·</span> ADMIN</p>'
new_branding = '<p>SOARING TO GREATER HEIGHTS <span>·</span> Management System <span>·</span> Secure Portal <span>·</span> ADMIN</p>'

if app.count(old_branding) != 1:
    raise SystemExit("Could not safely locate the school branding line. No changes applied.")

app = app.replace(old_branding, new_branding, 1)

# Add the visual design overrides at the end of the stylesheet
css += """

/* SEA ADMIN GLITTER AND SCHOOL PHOTO UPDATE */

/* Premium royal-blue school identity banner */
.sea-admin-app .admin-school-hero {
  position: relative;
  isolation: isolate;
  overflow: hidden;
  background:
    radial-gradient(ellipse at 15% 20%, rgba(87,151,255,.30), transparent 38%),
    radial-gradient(ellipse at 85% 80%, rgba(218,185,120,.18), transparent 35%),
    linear-gradient(118deg, #071638 0%, #103b91 48%, #071b48 100%);
  border: 1px solid rgba(218,185,120,.42);
  box-shadow:
    0 12px 30px rgba(7,22,56,.24),
    inset 0 1px 0 rgba(255,255,255,.15);
}

/* Fine glitter particles */
.sea-admin-app .admin-school-hero::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-image:
    radial-gradient(circle, rgba(255,255,255,.95) 1px, transparent 1.8px),
    radial-gradient(circle, rgba(235,203,139,.95) 1px, transparent 2px),
    radial-gradient(circle, rgba(126,180,255,.85) 1px, transparent 2px);
  background-size: 83px 71px, 127px 103px, 59px 119px;
  background-position: 8px 12px, 42px 31px, 21px 54px;
  opacity: .48;
  animation: sea-glitter 5s ease-in-out infinite alternate;
}

.sea-admin-app .admin-school-hero::after {
  content: "";
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background:
    linear-gradient(115deg, transparent 20%, rgba(255,255,255,.055) 48%, transparent 72%),
    radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.20));
}

.sea-admin-app .admin-school-hero-content {
  position: relative;
  z-index: 1;
}

.sea-admin-app .admin-school-hero-text {
  position: relative;
  z-index: 1;
}

.sea-admin-app .admin-school-hero p {
  color: #f0e4c7;
  line-height: 1.7;
}

.sea-admin-app .admin-school-mark {
  border-color: rgba(232,205,151,.65);
  background: rgba(255,255,255,.10);
  box-shadow: 0 0 18px rgba(218,185,120,.18);
}

@keyframes sea-glitter {
  from { opacity: .28; }
  to { opacity: .68; }
}

/* School photograph behind the Quick Access shortcuts */
.sea-admin-app .admin-shortcuts-panel {
  position: relative;
  isolation: isolate;
  overflow: hidden;
  background-image:
    linear-gradient(
      115deg,
      rgba(7,22,49,.60),
      rgba(12,39,83,.48) 55%,
      rgba(7,22,49,.62)
    ),
    url("/kinango-school-hero.webp");
  background-size: cover;
  background-position: center 48%;
  border: 1px solid rgba(218,185,120,.55);
  box-shadow: 0 9px 24px rgba(16,35,70,.15);
}

/* Keep the shortcut heading readable over the photograph */
.sea-admin-app .admin-shortcuts-heading {
  position: relative;
  z-index: 1;
  background: rgba(255,255,255,.91);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid rgba(255,255,255,.55);
}

.sea-admin-app .admin-shortcuts-grid {
  position: relative;
  z-index: 1;
  background: transparent;
  gap: 1px;
  padding: 1px;
}

/* Frosted-glass shortcut tiles */
.sea-admin-app .admin-shortcut {
  position: relative;
  background: rgba(255,255,255,.87);
  border: 1px solid rgba(255,255,255,.55);
  backdrop-filter: blur(7px);
  -webkit-backdrop-filter: blur(7px);
  transition:
    background .18s ease,
    transform .18s ease,
    box-shadow .18s ease;
}

.sea-admin-app .admin-shortcut:hover {
  background: rgba(255,255,255,.97);
  transform: translateY(-3px);
  box-shadow: 0 6px 16px rgba(0,0,0,.16);
}

.sea-admin-app .admin-shortcut strong {
  color: #10264b;
  font-weight: 800;
}

.sea-admin-app .admin-shortcut small {
  color: #52647e;
}

@media (max-width: 640px) {
  .sea-admin-app .admin-school-hero {
    background-position: center;
  }

  .sea-admin-app .admin-shortcuts-panel {
    background-position: center;
  }

  .sea-admin-app .admin-shortcut {
    background: rgba(255,255,255,.91);
  }
}
"""

app_path.write_text(app)
css_path.write_text(css)

print("SUCCESS: School banner and Quick Access visuals updated.")
print("SUCCESS: School badge, branding, motto and shortcut actions preserved.")
print("SUCCESS: Original files backed up.")
