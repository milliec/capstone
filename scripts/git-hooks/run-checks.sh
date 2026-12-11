#!/usr/bin/env bash
# Shared checks for the pre-commit and pre-push hooks (see CLAUDE.md "Checks to run after changing
# committed files"). This repo is PUBLIC, so every check fails closed: if a check cannot run, the
# hook stops rather than letting the commit through.
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1

fail=0
# Set to 1 when a check cannot run because this folder was not set up (no reference/ link, no .venv).
# That almost always means a worktree made by hand, so the end of the script says how to fix it.
setup_missing=0

# 1. Never let real source material or secrets into a commit.
#    (A pre-push run has nothing staged, so this only bites on pre-commit.)
staged="$(git diff --cached --name-only)"
# "(/|$)" also catches a symlink named exactly "reference" or ".venv": .gitignore's "reference/"
# only matches real folders, so a symlink to one shows up as an ordinary new file (2026-11-16).
if printf '%s\n' "$staged" | grep -qE '^(reference(/|$)|\.venv(/|$)|\.env$)'; then
  echo "BLOCKED: reference/, .venv or .env is staged. Unstage it with: git restore --staged <path>"
  fail=1
fi

# 2. Real-name scan (must print nothing). Fails closed if the identifier list is missing.
ids="reference/real-identifiers.txt"
if [ ! -f "$ids" ]; then
  echo "BLOCKED: $ids not found, so the real-name scan cannot run."
  fail=1
  setup_missing=1
else
  # -I skips binary files (images, snapshots): a text search cannot see a name drawn as pixels, and
  # compressed image bytes sometimes spell a listed word by chance (operator decision, 2026-11-17).
  hits="$(grep -rniwFI --exclude-dir=reference --exclude-dir=.venv --exclude-dir=node_modules --exclude-dir=.git \
    -f <(grep -vE '^(#|$)' "$ids") . 2>/dev/null)"
  if [ -n "$hits" ]; then
    echo "BLOCKED: real-name scan found matches (file:line shown, fix before committing):"
    # Show file and line only, so this output never re-prints the real name itself.
    printf '%s\n' "$hits" | cut -d: -f1,2
    fail=1
  fi
fi

# 3. Framework validator.
if [ ! -x .venv/bin/aamad ]; then
  echo "BLOCKED: .venv/bin/aamad not found, so the framework validator cannot run."
  fail=1
  setup_missing=1
else
  out="$(.venv/bin/aamad validate 2>&1)"
  status=$?
  printf '%s\n' "$out"
  if [ "$status" -ne 0 ]; then
    # Every validator error blocks. (The temporary "qa.md missing" exception, H-002, ended when
    # @qa.eng wrote project-context/2.build/qa.md.)
    echo "BLOCKED: aamad validate reported issues."
    fail=1
  fi
fi

# 4. Lint (ruff). Same command as CI (.github/workflows/ci.yml, "Lint (ruff)"), so a lint error is
#    caught here instead of after the push. Fails closed if ruff is not installed in the venv.
if [ ! -x .venv/bin/ruff ]; then
  echo "BLOCKED: .venv/bin/ruff not found, so the lint check cannot run."
  fail=1
  setup_missing=1
else
  if ! .venv/bin/ruff check backend tests; then
    echo "BLOCKED: ruff check reported issues (same command as CI)."
    fail=1
  fi
fi

# 5. Say how to fix a folder that was not set up (learning notes, theme 4: the third hand-made worktree
#    on 2026-12-11). Printed once, after the BLOCKED lines. Never a reason to skip the hook.
if [ "$setup_missing" -eq 1 ]; then
  echo
  echo "This folder is not set up for the checks. Make worktrees with:"
  echo "  scripts/new-session.sh <persona> <new-branch>   (run from the main folder)"
  echo "To fix this folder instead: link reference/ from the main folder, then run: make install"
  echo "Do not use --no-verify."
fi

exit "$fail"
