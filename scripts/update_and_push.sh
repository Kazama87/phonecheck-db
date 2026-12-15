#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
export HOME=/data/data/com.termux/files/home
export PATH=/data/data/com.termux/files/usr/bin:/system/bin:$PATH
cd "$(dirname "$0")/.."
python3 scripts/update_db.py >> update.log 2>&1
git add signatures.json
if git diff --cached --quiet; then
  exit 0
fi
git commit -m "chore: update signature database" >> update.log 2>&1
git push origin main >> update.log 2>&1
