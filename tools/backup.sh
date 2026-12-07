#!/bin/bash
# Backup of the whole project, including the private folder that GitHub never sees.
#
# What it does, in plain words:
# 1. Saves a version of private/ in its own local history (a git repo with no remote,
#    so nothing leaves this computer).
# 2. Writes a dated zip of the whole project to ~/Backups/e-for-a-cause-paper/
#    and keeps the 20 newest.
#
# Usage: bash tools/backup.sh "what changed"
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MSG="${1:-backup}"
DEST="$HOME/Backups/e-for-a-cause-paper"
STAMP="$(date +%Y-%m-%d_%H%M%S)"

cd "$ROOT/private"
if [ ! -d .git ]; then
  git init -q
  printf '.DS_Store\n' > .gitignore
fi
if [ -n "$(git remote)" ]; then
  echo "private/ must not have a remote; refusing." >&2
  exit 1
fi
git add -A
git commit -q -m "$MSG" || true   # nothing to commit is fine

mkdir -p "$DEST"
cd "$ROOT/.."
zip -qr "$DEST/$STAMP.zip" "$(basename "$ROOT")" -x '*/.DS_Store'
ls -1t "$DEST"/*.zip | tail -n +21 | xargs -r rm -f
echo "Backup: $DEST/$STAMP.zip ($(du -h "$DEST/$STAMP.zip" | cut -f1)); private history: $(git -C "$ROOT/private" rev-list --count HEAD) versions"
