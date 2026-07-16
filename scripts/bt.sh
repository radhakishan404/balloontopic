#!/bin/bash
set -euo pipefail

BT_DIR=".balloontopic"
TOPICS_DIR="$BT_DIR/topics"
ACTIVE_FILE="$BT_DIR/active.json"

cmd_init() {
  mkdir -p "$TOPICS_DIR"
  if [ ! -f "$ACTIVE_FILE" ]; then
    echo '{ "active_topic_id": null }' > "$ACTIVE_FILE"
  fi
  if [ -f .gitignore ]; then
    grep -qxF '.balloontopic/' .gitignore 2>/dev/null || echo '.balloontopic/' >> .gitignore
  else
    echo '.balloontopic/' > .gitignore
  fi
  echo "BalloonTopic initialized in $BT_DIR/"
}

cmd_create() {
  local id="$1"
  local title="${2:-$id}"
  local branch="${3:-feature/$id}"
  local base_branch="${4:-main}"
  local description="${5:-}"

  if [ ! -d "$TOPICS_DIR" ]; then
    cmd_init
  fi

  local now
  now=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

  cat > "$TOPICS_DIR/$id.json" <<ENDJSON
{
  "id": "$id",
  "title": "$title",
  "branch": "$branch",
  "base_branch": "$base_branch",
  "status": "active",
  "created_at": "$now",
  "last_active": "$now",
  "description": "$description",
  "progress": [],
  "todos": [],
  "key_files": [],
  "notes": "",
  "deploy_notes": "",
  "pr": null
}
ENDJSON

  echo '{ "active_topic_id": "'"$id"'" }' > "$ACTIVE_FILE"
  echo "Topic '$id' created."
}

cmd_list() {
  if [ ! -d "$TOPICS_DIR" ]; then
    echo "No topics found. Run 'bt init' first."
    exit 0
  fi

  local active_id=""
  if [ -f "$ACTIVE_FILE" ]; then
    active_id=$(python3 -c "import json,sys; print(json.load(open('$ACTIVE_FILE')).get('active_topic_id','') or '')" 2>/dev/null || echo "")
  fi

  local count=0
  printf "%-20s | %-25s | %-10s | %-20s | %s\n" "ID" "Branch" "Status" "Last Active" ""
  printf "%-20s-+-%-25s-+-%-10s-+-%-20s-+-%s\n" "--------------------" "-------------------------" "----------" "--------------------" ""

  for f in "$TOPICS_DIR"/*.json; do
    [ -f "$f" ] || continue
    count=$((count + 1))

    local info
    info=$(python3 -c "
import json, sys
t = json.load(open('$f'))
marker = ' <-- current' if t['id'] == '$active_id' else ''
print(f\"{t['id']}|{t['branch']}|{t['status']}|{t['last_active']}|{marker}\")
" 2>/dev/null) || continue

    IFS='|' read -r tid tbranch tstatus tlast tmarker <<< "$info"
    printf "%-20s | %-25s | %-10s | %-20s | %s\n" "$tid" "$tbranch" "$tstatus" "$tlast" "$tmarker"
  done

  if [ "$count" -eq 0 ]; then
    echo "(no topics yet)"
  fi
}

cmd_show() {
  local id="$1"
  local file="$TOPICS_DIR/$id.json"

  if [ ! -f "$file" ]; then
    echo "Topic '$id' not found."
    exit 1
  fi

  python3 -c "
import json, sys
t = json.load(open('$file'))
print(f\"=== {t['title']} ===\")
print(f\"ID:          {t['id']}\")
print(f\"Branch:      {t['branch']}\")
print(f\"Base:        {t['base_branch']}\")
print(f\"Status:      {t['status']}\")
print(f\"Created:     {t['created_at']}\")
print(f\"Last Active: {t['last_active']}\")
print(f\"Description: {t['description']}\")
print()
if t.get('progress'):
    print('Progress:')
    for p in t['progress']:
        print(f'  - {p}')
    print()
if t.get('todos'):
    print('TODOs:')
    for td in t['todos']:
        done = 'x' if td.get('done') else ' '
        print(f'  [{done}] {td[\"text\"]}')
    print()
if t.get('key_files'):
    print('Key Files:')
    for f in t['key_files']:
        print(f'  - {f}')
    print()
if t.get('notes'):
    print(f\"Notes: {t['notes']}\")
    print()
if t.get('deploy_notes'):
    print(f\"Deploy: {t['deploy_notes']}\")
    print()
if t.get('pr'):
    pr = t['pr']
    print(f\"PR: #{pr.get('number','')} - {pr.get('url','')}\")
    print(f\"PR Status: {pr.get('status','')}\")
"
}

cmd_active() {
  if [ ! -f "$ACTIVE_FILE" ]; then
    echo "No active topic."
    exit 0
  fi

  local active_id
  active_id=$(python3 -c "import json; print(json.load(open('$ACTIVE_FILE')).get('active_topic_id','') or '')" 2>/dev/null || echo "")

  if [ -z "$active_id" ]; then
    echo "No active topic."
    exit 0
  fi

  cmd_show "$active_id"
}

cmd_set_active() {
  local id="$1"
  echo '{ "active_topic_id": "'"$id"'" }' > "$ACTIVE_FILE"
}

cmd_search() {
  local query="$1"
  if [ ! -d "$TOPICS_DIR" ]; then
    echo "No topics found."
    exit 0
  fi

  for f in "$TOPICS_DIR"/*.json; do
    [ -f "$f" ] || continue
    python3 -c "
import json, sys
t = json.load(open('$f'))
q = '$query'.lower()
searchable = ' '.join([t['id'], t['title'], t['description'], t.get('branch','')]).lower()
if q in searchable:
    print(f\"{t['id']} | {t['title']} | {t['branch']} | {t['status']}\")
" 2>/dev/null
  done
}

usage() {
  cat <<EOF
BalloonTopic - persistent feature context manager

Usage: bt.sh <command> [args]

Commands:
  init                         Initialize .balloontopic in current project
  create <id> [title] [branch] [base] [desc]  Create a new topic
  list                         List all topics
  show <id>                    Show topic details
  active                       Show currently active topic
  set-active <id>              Set the active topic
  search <query>               Search topics by keyword
  capture [id] [--demo]        Save a GPT-5.6 context capsule
  resume [id] [--demo]         Detect repository drift before continuing
  explain [id] [--demo]        Explain relevant architecture and risks

EOF
}

case "${1:-}" in
  init)       cmd_init ;;
  create)     shift; cmd_create "$@" ;;
  list)       cmd_list ;;
  show)       shift; cmd_show "$1" ;;
  active)     cmd_active ;;
  set-active) shift; cmd_set_active "$1" ;;
  search)     shift; cmd_search "$1" ;;
  capture|resume|explain)
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    python3 "$SCRIPT_DIR/bt.py" "$@"
    ;;
  *)          usage ;;
esac
