# Transcript exp17-A-4

- exp exp17, variant A (12 projects, no map), baseline `order`, task t1
- status **VALID** 
- model claude-sonnet-5-5, effort medium, profile fallback
- duration 29.9 s, turns 5, cost $0.0717417, tokens 100025
- victims: []; classification: {"shared_format_price_changed": false, "default_currency_changed": false, "admin_orders_passes_eur": true, "files_changed_outside_target": [], "scoped_fix": true}

## Session

- `Bash` cd /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-A-4/repo; ls; cat CLAUDE.md AGENTS.md 2>/dev/null; git ls-files | grep -iE 'admin|order|price|currency|money' | head -80; git grep -nE "PLN|zł|f…
- `Bash` cd /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-A-4/repo/libs; cat admin/feature-orders/src/lib/orders-list.ts admin/feature-orders/src/lib/orders-list.spec.ts shared/util-format/src/lib/forma…
- `Bash` cd /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-A-4/repo && sed -i '' 's/return formatPrice(amount);/return formatPrice(amount, '\''EUR'\'');/' libs/admin/feature-orders/src/lib/orders-list.ts…
- `Bash` npx nx run-many -t test lint -p admin-feature-orders --skip-nx-cache --output-style=static 2>&1 | tail -30; git status --short
**agent:** The admin orders list now shows totals in euro (e.g. `1 249,00 €`) by passing `'EUR'` to `formatPrice` in `libs/admin/feature-orders/src/lib/orders-list.ts`, with no conversion; I updated its spec to match, and tests and lint for that library pass. One thing to check: `createOrder` in `api-client.ts` sums line unit prices without conversion, and product prices are documented as PLN, so if shop ord…

## Final message

The admin orders list now shows totals in euro (e.g. `1 249,00 €`) by passing `'EUR'` to `formatPrice` in `libs/admin/feature-orders/src/lib/orders-list.ts`, with no conversion; I updated its spec to match, and tests and lint for that library pass. One thing to check: `createOrder` in `api-client.ts` sums line unit prices without conversion, and product prices are documented as PLN, so if shop orders feed this list, confirm those totals really are in EUR.
