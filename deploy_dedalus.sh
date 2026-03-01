#!/usr/bin/env bash
set -euo pipefail

REPO_NAME="${1:-dedalus-mcp}"
VISIBILITY="${2:-public}" # public or private

if ! command -v gh >/dev/null 2>&1; then
  echo "gh CLI not found. Install GitHub CLI first."
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "GitHub auth invalid. Run: gh auth login -h github.com"
  exit 1
fi

if [ ! -d .git ]; then
  git init
fi

git add .
if ! git diff --cached --quiet; then
  git commit -m "Initial minimal Dedalus MCP server"
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  gh repo create "$REPO_NAME" --"$VISIBILITY" --source=. --remote=origin --push
else
  git push -u origin HEAD
fi

echo
echo "Repo is pushed. Next:"
echo "1) Open https://www.dedaluslabs.ai/dashboard"
echo "2) Add Server -> select this repo -> Deploy"
