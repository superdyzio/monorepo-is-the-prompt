#!/usr/bin/env bash
# Mask the lab author's e-mail where agents echoed `git log` into recorded output (same replacement as commit da4df3b).
# Usage: harness/expl/mask_email.sh <email> [dir...]   (default dir: results/expl)
set -euo pipefail
email="$1"; shift
dirs=("${@:-results/expl}")
files=$(grep -rlF "$email" "${dirs[@]}" 2>/dev/null || true)
for f in $files; do
  python3 - "$f" "$email" <<'PY'
import sys
p, e = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8', errors='surrogateescape').read()
open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s.replace(e, 'author-email-masked'))
PY
  echo "masked: $f"
done
