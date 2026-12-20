#!/usr/bin/env bash
# Live A/B demo of Exp3: one sentence, two Nx repos, two agents in parallel, about 45 s.
#
#   demo/live-exp3-ab.sh --prepare   # before the talk, with network: build both repos, npm ci, warm the Nx MCP cache
#   demo/live-exp3-ab.sh --check     # after --prepare: checks both repos and the Claude Code login (one tiny call)
#   demo/live-exp3-ab.sh             # on stage: reset both repos, run both agents, then show what each changed
#   demo/live-exp3-ab.sh --show      # print the result of the last run again (no agents)
#   demo/live-exp3-ab.sh --replay    # fallback without network or login: replay recorded runs exp3-E-1 and exp3-F-2
#
# Same set-up as the experiment (harness/run_one.py, profile "fallback"): Sonnet, effort medium, Nx plugin skills via
# --plugin-dir, Nx MCP --minimal, project settings only, no user CLAUDE.md, no auto memory, task tasks/t3.md.
#   messy (a) = baseline/chaos + the Nx AI files of order-nx-ai ("Project setup" commit), i.e. variant E
#   tidy  (b) = baseline/order-nx-ai, i.e. variant F
# Both repos sit in neutral paths (DEMO_DIR/a/repo, DEMO_DIR/b/repo) with no remote, so the agent sees no lab names.
# Needs: node 24, npm, git, python3, claude (logged in). macOS bash 3.2 is fine.
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"
DEMO_DIR="${DEMO_DIR:-/tmp/shop-demo}"
GITHUB_URL="https://github.com/superdyzio/monorepo-is-the-prompt.git"
MODE="${1:-}"
A="$DEMO_DIR/a/repo"
B="$DEMO_DIR/b/repo"
PLUGIN="$DEMO_DIR/_plugins/nx"
MCP="$DEMO_DIR/_mcp/nx-minimal.json"
GIT_SETUP=(git -c user.name="Shop Dev" -c user.email="dev@kawiarnia.example")
say()  { printf '\n\033[1;35m▶ %s\033[0m\n' "$*"; }
die()  { printf '\n\033[1;31m✖ %s\033[0m\n' "$*" >&2; exit 1; }

# ------------------------------------------------------------------ prepare
fetch_branch() { # <dir> <branch>: a fresh repo whose main = baseline/<branch>, no remote
  local dir="$1" br="$2" ref=""
  rm -rf "$dir"; mkdir -p "$dir"
  git -C "$dir" init -q
  for r in "refs/heads/baseline/$br" "refs/remotes/origin/baseline/$br"; do
    if git -C "$LAB" rev-parse -q --verify "$r" >/dev/null; then ref="$r"; break; fi
  done
  if [ -n "$ref" ]; then
    git -C "$dir" fetch -q "$LAB" "$ref"
  else
    git -C "$dir" fetch -q "$GITHUB_URL" "baseline/$br"
  fi
  git -C "$dir" checkout -q -B main FETCH_HEAD
}

prepare() {
  command -v node >/dev/null || die "node not found"
  case "$(node --version)" in v24*) ;; *) echo "warning: node $(node --version); the experiment used node 24" ;; esac
  say "Tidy repo (b): baseline/order-nx-ai"
  fetch_branch "$B" order-nx-ai
  say "Messy repo (a): baseline/chaos + the same Nx AI files (CLAUDE.md, .claude/, .gitignore)"
  fetch_branch "$A" chaos
  cp "$B/CLAUDE.md" "$A/CLAUDE.md"
  rm -rf "$A/.claude"; cp -R "$B/.claude" "$A/.claude"
  cp "$B/.gitignore" "$A/.gitignore"
  (cd "$A" && "${GIT_SETUP[@]}" add -A && "${GIT_SETUP[@]}" commit -q -m "Project setup")
  say "Plugin and MCP config outside the repos"
  rm -rf "$PLUGIN" "$DEMO_DIR/_mcp"; mkdir -p "$(dirname "$PLUGIN")" "$DEMO_DIR/_mcp"
  cp -R "$LAB/harness/plugins/nx" "$PLUGIN"
  cp "$LAB/harness/mcp/nx-minimal.json" "$MCP"
  say "npm ci in both repos (a minute or two each)"
  (cd "$B" && npm ci --no-audit --no-fund --loglevel=error)
  (cd "$A" && npm ci --no-audit --no-fund --loglevel=error)
  say "Warming the Nx MCP package cache"
  "$LAB/harness/bin/timeout" 120s npx -y nx-mcp@0.25.4 --help </dev/null >/dev/null 2>&1 || true
  say "Prepared in $DEMO_DIR. Next: $0 --check"
}

# ------------------------------------------------------------------ reset (before every run)
reset_repo() { # <repo>
  local repo="$1"
  [ -d "$repo/node_modules" ] || die "$repo is not prepared: run $0 --prepare"
  git -C "$repo" checkout -q -f main
  git -C "$repo" reset -q --hard main
  git -C "$repo" clean -fdq
  git -C "$repo" branch -D feature/task >/dev/null 2>&1 || true
  git -C "$repo" checkout -q -b feature/task
  rm -f "$(dirname "$repo")/stream.jsonl" "$(dirname "$repo")/stream.jsonl.err"
}

# ------------------------------------------------------------------ check
check() {
  local ok=1
  for side in a b; do
    local repo="$DEMO_DIR/$side/repo"
    if [ -d "$repo/node_modules" ]; then
      echo "  $side: $(git -C "$repo" log -1 --format='%s' main) · $(cd "$repo" && NX_DAEMON=false NX_NO_CLOUD=true npx nx show projects --json 2>/dev/null | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))' 2>/dev/null || echo '?') Nx projects (expect 12)"
    else
      echo "  $side: NOT prepared"; ok=0
    fi
  done
  grep -q "scope:admin" "$B/eslint.config.mjs" && echo "  b: module boundaries present" || { echo "  b: no module boundaries?!"; ok=0; }
  if [ -d "$PLUGIN/skills" ] && [ -f "$MCP" ]; then
    echo "  Nx plugin: $(ls "$PLUGIN/skills" | wc -l | tr -d ' ') skills · MCP config present"
  else
    echo "  Nx plugin or MCP config missing"; ok=0
  fi
  command -v claude >/dev/null || die "claude not found"
  echo "  claude $(claude --version 2>/dev/null | head -1)"
  local reply
  reply="$(cd "$DEMO_DIR" && env -u CLAUDECODE claude -p "Reply with the single word OK." --model haiku --max-turns 1 \
      --setting-sources project,local --strict-mcp-config </dev/null 2>&1 | head -3 | tr '\n' ' ')" || true
  case "$reply" in
    *OK*) echo "  login: OK (one tiny Haiku call)" ;;
    *)    echo "  login: FAILED: $reply"; ok=0 ;;
  esac
  [ "$ok" = 1 ] && say "Ready." || die "Not ready: see the lines above"
}

# ------------------------------------------------------------------ run
PIDS=""
cleanup() { for p in $PIDS; do kill "$p" 2>/dev/null || true; done; }

header() {
  printf '\n\033[1mThe task, word for word, to both agents:\033[0m\n'
  printf '  \033[3m%s\033[0m\n' "$(tr '\n' ' ' < "$LAB/tasks/t3.md")"
  printf '  \033[1;38;5;208mmessy\033[0m  no tags, no boundary rules      \033[1;38;5;39mtidy\033[0m  scope/type tags + enforce-module-boundaries\n'
  printf '  both: Sonnet, effort medium, Nx AI (CLAUDE.md, Nx skills, Nx MCP)\n\n'
}

run_live() {
  command -v claude >/dev/null || die "claude not found"
  [ -f "$MCP" ] && [ -d "$PLUGIN" ] || die "not prepared: run $0 --prepare"
  reset_repo "$A"; reset_repo "$B"
  local task settings
  task="$(cat "$LAB/tasks/t3.md")"
  settings="{\"claudeMdExcludes\":[\"$HOME/.claude/CLAUDE.md\",\"**/.claude/CLAUDE.md\"],\"autoMemoryEnabled\":false}"
  header
  trap cleanup INT TERM EXIT
  for side in a b; do
    local repo="$DEMO_DIR/$side/repo" out="$DEMO_DIR/$side/stream.jsonl"
    ( cd "$repo" && exec env -u CLAUDECODE -u CLAUDE_CODE_EFFORT_LEVEL \
        CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 ENABLE_CLAUDEAI_MCP_SERVERS=false NX_NO_CLOUD=true NX_TUI=false \
        DISABLE_AUTOUPDATER=1 \
        claude -p "$task" --model sonnet --effort medium --output-format stream-json --verbose \
          --max-turns 80 --max-budget-usd 5 --permission-mode bypassPermissions --permission-prompts none \
          --strict-mcp-config --mcp-config "$MCP" \
          --disallowedTools Workflow RemoteTrigger CronCreate CronDelete ScheduleWakeup PushNotification \
          --plugin-dir "$PLUGIN" --setting-sources project,local --settings "$settings" \
    ) </dev/null >"$out" 2>"$out.err" &
    PIDS="$PIDS $!"
  done
  # shellcheck disable=SC2086
  python3 "$LAB/demo/ab_view.py" "$DEMO_DIR" --pids $PIDS
}

run_replay() {
  reset_repo "$A"; reset_repo "$B"
  printf '\n\033[1;33mREPLAY of recorded runs exp3-E-1 (messy) and exp3-F-2 (tidy), not live\033[0m\n'
  header
  trap cleanup INT TERM EXIT
  python3 "$LAB/demo/ab_replay.py" "$LAB/results/raw/exp3-E-1" "$A" >"$DEMO_DIR/a/stream.jsonl" 2>/dev/null &
  PIDS="$PIDS $!"
  python3 "$LAB/demo/ab_replay.py" "$LAB/results/raw/exp3-F-2" "$B" >"$DEMO_DIR/b/stream.jsonl" 2>/dev/null &
  PIDS="$PIDS $!"
  # shellcheck disable=SC2086
  python3 "$LAB/demo/ab_view.py" "$DEMO_DIR" --pids $PIDS
}

case "$MODE" in
  --prepare) prepare ;;
  --check)   check ;;
  --show)    python3 "$LAB/demo/ab_view.py" "$DEMO_DIR" --summary-only ;;
  --replay)  run_replay ;;
  "")        run_live ;;
  *) sed -n '2,8p' "$0"; exit 2 ;;
esac
