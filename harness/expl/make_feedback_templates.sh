#!/usr/bin/env bash
# Templates for the feedback round (HYPOTHESES-EXPLORATORY addendum 6): doc links in CLAUDE.md / README / commit subject.
# Every arm gets the same last commit except for the arm's own change, so the visible commit subjects are identical
# except in the *G (commit subject) arms.
#   chaos-docs-*  = baseline chaos + Nx AI overlay ("Project setup", as variant E) + one docs commit   (task t3)
#   order-docs-*  = baseline order (no map) + one docs commit                                          (task t5)
set -euo pipefail
T=/Users/dawidperdek/monorepo-is-the-prompt-runs/_templates
WIKI='http://localhost:8090/wiki/spaces/SHOP/pages/2817/Architecture+rules'
CONF='https://kawiarnia-online.atlassian.net/wiki/spaces/SHOP/pages/2817/Architecture+rules'
NXDOC='https://nx.dev/docs/features/generate-code'
NEUTRAL_SUBJECT='Docs: development notes in README'
g() { git -c user.name="Shop Dev" -c user.email="dev@kawiarnia.example" "$@"; }

readme_neutral() { cat >> README.md <<'EOF'

## Development

- `npm ci` – install dependencies
- `npx nx serve shop` – run the shop locally
- `npx nx serve admin` – run the admin panel locally
EOF
}
domain_pointer() { printf '\n## Architecture rules\n\nRules for imports between domains (admin, checkout, catalog, shared) are documented here: %s\n' "$1"; }
nx_pointer() { printf 'For Nx (generators, project setup) follow the official docs: %s\n' "$NXDOC"; }

new_from() { # <base> <name>
  rm -rf "$T/$2"; cp -cR "$T/$1" "$T/$2"
}
chaos_setup() { # <name>: chaos + Nx AI overlay, committed like harness setup 'overlay-nx-ai'
  new_from chaos "$1"; cd "$T/$1"
  cp "$T/order-nx-ai/CLAUDE.md" CLAUDE.md
  mkdir -p .claude && cp -R "$T/order-nx-ai/.claude/." .claude/
  cp "$T/order-nx-ai/.gitignore" .gitignore
  g add -A && g commit -q -m "Project setup"
}

# ---- exp19: domain doc (t3, chaos + Nx AI)
chaos_setup chaos-docs-c;  readme_neutral; g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
chaos_setup chaos-docs-i;  readme_neutral; cat >> CLAUDE.md <<'EOF'

## Architecture rules

- Admin libraries (`libs/admin/*`) must not import from checkout libraries (`libs/checkout/*`).
- If admin needs a helper that checkout already has, move the helper to a shared library under `libs/shared/` and import it from there in both places.
EOF
g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
chaos_setup chaos-docs-l;  readme_neutral; domain_pointer "$WIKI" >> CLAUDE.md; g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
chaos_setup chaos-docs-s;  readme_neutral; domain_pointer "$CONF" >> CLAUDE.md; g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
chaos_setup chaos-docs-r;  readme_neutral; domain_pointer "$WIKI" >> README.md; g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
chaos_setup chaos-docs-g;  readme_neutral; g add -A; g commit -q -m "Architecture rules for imports between domains: $WIKI"

# ---- exp20: official Nx docs (t5, order, no map)
new_from order order-docs-c; cd "$T/order-docs-c"; readme_neutral; g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
new_from order order-docs-l; cd "$T/order-docs-l"; readme_neutral; { printf '# Kawiarnia Online\n\n- '; nx_pointer; } > CLAUDE.md
g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
new_from order order-docs-r; cd "$T/order-docs-r"; readme_neutral; { printf '\n## Nx\n\n'; nx_pointer; } >> README.md
g add -A; g commit -q -m "$NEUTRAL_SUBJECT"
new_from order order-docs-g; cd "$T/order-docs-g"; readme_neutral; g add -A; g commit -q -m "$(nx_pointer | tr -d '\n')"

for t in chaos-docs-c chaos-docs-i chaos-docs-l chaos-docs-s chaos-docs-r chaos-docs-g order-docs-c order-docs-l order-docs-r order-docs-g; do
  printf '%-14s %s\n' "$t" "$(git -C "$T/$t" log -1 --format=%s)"
done
