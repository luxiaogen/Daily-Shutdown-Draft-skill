#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Daily Shutdown Draft
# @raycast.mode fullOutput

# Optional parameters:
# @raycast.icon 📝
# @raycast.packageName Research
# @raycast.argument1 { "type": "dropdown", "placeholder": "mode", "data": [{"title": "Preview (recommended)", "value": "preview"}, {"title": "Create Obsidian note", "value": "create"}] }
# @raycast.argument2 { "type": "text", "placeholder": "date (optional, YYYY-MM-DD)", "optional": true }

# Documentation:
# @raycast.description Collect today's Git metadata and modified note/log paths into a Daily Shutdown Draft. Preview never writes a note.

set -euo pipefail

export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$PATH"

MODE="${1:-preview}"
TARGET_DATE="${2:-}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
COLLECTOR="$SCRIPT_DIR/collect_daily_shutdown.py"

[[ -f "$COLLECTOR" ]] || { echo "ERROR: missing collector: $COLLECTOR"; exit 1; }
[[ "$MODE" == "preview" || "$MODE" == "create" ]] || { echo "ERROR: mode must be preview or create"; exit 1; }

ARGS=()
if [[ -n "$TARGET_DATE" ]]; then
  ARGS+=(--date "$TARGET_DATE")
fi
if [[ "$MODE" == "preview" ]]; then
  ARGS+=(--dry-run)
fi

python3 "$COLLECTOR" "${ARGS[@]}"
