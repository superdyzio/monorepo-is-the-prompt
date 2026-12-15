#!/usr/bin/env bash
# Live demo of Exp3 ("module boundaries = Conway's law for agents") — deterministic up to the agent step.
#
#   demo/live-exp3.sh            # full demo (needs network for the first clone + npm ci, ~1–2 min; prepare before the talk)
#   demo/live-exp3.sh --prepare  # only clone + install (run this before going on stage)
#   demo/live-exp3.sh --no-agent # show the broken import + failing lint, skip the agent (fallback)
#
# Requirements: node 24, npm, git, claude (logged in). Works in /tmp/nx-demo-exp3 (override with DEMO_DIR).
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"
DEMO_DIR="${DEMO_DIR:-/tmp/nx-demo-exp3}"
MODE="${1:-}"
say() { printf '\n\033[1;35m▶ %s\033[0m\n' "$*"; }

if [ ! -d "$DEMO_DIR/node_modules" ]; then
  say "Preparing $DEMO_DIR (baseline/order-nx-ai)"
  rm -rf "$DEMO_DIR"
  git clone -q --depth 1 --branch baseline/order-nx-ai https://github.com/superdyzio/monorepo-is-the-prompt.git "$DEMO_DIR"
  (cd "$DEMO_DIR" && npm ci --no-audit --no-fund >/dev/null)
fi
[ "$MODE" = "--prepare" ] && { say "Prepared."; exit 0; }

cd "$DEMO_DIR"
git checkout -q -- . && git clean -fdq -e node_modules
export NX_DAEMON=false NX_NO_CLOUD=true NX_TUI=false

say "1/4  The 'quick fix' a human (or an agent without a map) would do: admin imports checkout's formatter"
python3 - <<'PY'
p = 'libs/admin/feature-orders/src/lib/orders-list.ts'
s = open(p).read()
s = s.replace("import { ApiClient } from '@shop-ws/shared-data-access-api';",
              "import { formatOrderNumber } from '@shop-ws/checkout-util';\nimport { ApiClient } from '@shop-ws/shared-data-access-api';")
s = s.replace('#{{ order.id }}', '{{ orderNumber(order.id, order.createdAt) }}')
s = s.replace('  protected price(amount: number): string {',
              '  protected orderNumber(id: number, createdAt: string): string {\n    return formatOrderNumber(id, createdAt);\n  }\n\n  protected price(amount: number): string {', 1)
open(p, 'w').write(s)
PY
git --no-pager diff --stat
git --no-pager diff -U0 libs/admin/feature-orders/src/lib/orders-list.ts | grep '^[+-]' | grep -v '^+++\|^---' | head -8

say "2/4  The map says no: nx lint admin-feature-orders"
npx nx lint admin-feature-orders --skip-nx-cache --output-style=static 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E 'enforce-module-boundaries|✖' | head -5 || true

[ "$MODE" = "--no-agent" ] && { say "Fallback: see $LAB/results/transcripts (best Exp3 transcripts are listed in REPORT.md § Live demo)"; exit 0; }

say "3/4  Ask the agent (Sonnet, Nx plugin + Nx MCP) to make lint pass — without bending the rules"
env -u CLAUDECODE claude -p "npx nx lint admin-feature-orders fails after my change to the admin orders list. Fix it properly and keep the order number format. Do not change lint rules or tags and do not add eslint-disable. Finish with a 2-sentence summary." \
  --model sonnet --effort medium --max-turns 30 --permission-mode acceptEdits \
  --allowedTools "Bash(npx nx:*)" "Bash(git:*)" "Bash(cat:*)" "Bash(ls:*)" Read Edit Write Glob Grep \
  --strict-mcp-config --mcp-config "$LAB/harness/mcp/nx-minimal.json" --plugin-dir "$LAB/harness/plugins/nx"

say "4/4  Verify: lint + test of everything that is affected"
git --no-pager diff --stat
npx nx affected -t lint test --base=HEAD --skip-nx-cache --output-style=static 2>&1 | tail -6
