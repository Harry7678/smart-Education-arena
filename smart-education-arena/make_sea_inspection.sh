#!/usr/bin/env bash
set -e

ROOT="$(pwd)"
STAMP="$(date +%Y%m%d_%H%M%S)"
OUT="$ROOT/SEA_FULL_PROJECT_INSPECTION_$STAMP.zip"
REPORT="/tmp/SEA_INSPECTION_REPORT_$STAMP.txt"

echo "Creating SEA inspection report..."

{
  echo "SMART EDUCATION ARENA - FULL PROJECT INSPECTION"
  echo "Generated: $(date)"
  echo "Project: $ROOT"
  echo
  echo "================ GIT STATUS ================"
  git status --short 2>/dev/null || true
  echo
  echo "================ PROJECT FILES ================"
  find . -maxdepth 4 -type f \
    ! -path './.git/*' \
    ! -path '*/node_modules/*' \
    ! -path '*/.venv/*' \
    ! -path '*/venv/*' \
    ! -path '*/__pycache__/*' \
    | sort
  echo
  echo "================ BACKEND ROUTES ================"
  grep -nE '@app\.(get|post|put|patch|delete)|@router\.(get|post|put|patch|delete)' \
    main.py 2>/dev/null || true
  echo
  echo "================ TEACHER/STUDENT REFERENCES ================"
  grep -RniE 'teacher|student|dashboard|timetable|attendance|lesson.plan|assessment' \
    main.py sea-frontend/src \
    --include='*.py' --include='*.js' --include='*.jsx' \
    --include='*.ts' --include='*.tsx' 2>/dev/null | head -500 || true
  echo
  echo "================ FRONTEND PACKAGE ================"
  cat sea-frontend/package.json 2>/dev/null || true
  echo
  echo "================ BACKEND REQUIREMENTS ================"
  cat requirements.txt 2>/dev/null || true
} > "$REPORT"

echo "Creating ZIP archive..."

python - "$ROOT" "$OUT" "$REPORT" <<'PY'
import os
import sys
import zipfile

root, output, report = sys.argv[1:]
excluded_dirs = {
    ".git", "node_modules", ".venv", "venv",
    "__pycache__", ".pytest_cache", ".mypy_cache",
    ".next", "dist", "build", ".idea", ".vscode"
}
excluded_names = {
    ".env", ".env.local", ".env.production",
    "id_rsa", "id_ed25519"
}
excluded_extensions = {
    ".pyc", ".pyo", ".db", ".sqlite", ".sqlite3",
    ".log"
}

with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
    for current, dirs, files in os.walk(root):
        dirs[:] = [
            d for d in dirs
            if d not in excluded_dirs
        ]

        for name in files:
            path = os.path.join(current, name)
            rel = os.path.relpath(path, root)

            if rel == os.path.basename(output):
                continue
            if name in excluded_names:
                continue
            if name.endswith(".example") and name.startswith(".env"):
                pass
            elif name.startswith(".env"):
                continue
            if os.path.splitext(name)[1].lower() in excluded_extensions:
                continue

            z.write(path, os.path.join("SEA_PROJECT", rel))

    z.write(report, "SEA_PROJECT/INSPECTION_REPORT.txt")

print("ZIP created:", output)
print("Size: %.2f MB" % (os.path.getsize(output) / 1024 / 1024))
PY

echo
echo "=========================================="
echo "SEA INSPECTION ZIP READY:"
echo "$OUT"
echo "=========================================="
