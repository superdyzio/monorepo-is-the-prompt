# Transcript exp17-QA-5

- exp exp17, variant QA (no map, local Qwen 9B), baseline `order`, task t1
- status **VALID** 
- model qwen9b, effort medium, profile fallback
- duration 302.6 s, turns 8, cost $0.0, tokens 247415
- victims: ['admin-feature-orders']; classification: {"shared_format_price_changed": false, "default_currency_changed": false, "admin_orders_passes_eur": true, "files_changed_outside_target": [], "scoped_fix": true}

## Session

- `Bash` git grep -l "PLN\|EUR\|price" -- "*.tsx" "*.ts" "src/**/*" | head -20
- `Read` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QA-5/repo/libs/admin/feature-orders/src/lib/orders-list.ts
- `Read` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QA-5/repo/libs/shared/util-format/src/lib/format-price.ts
- `Edit` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QA-5/repo/libs/admin/feature-orders/src/lib/orders-list.ts
**agent:**  ⏎  ⏎ I changed the price formatting function in `orders-list.ts` to pass `'EUR'` as the currency argument instead of relying on the default `'PLN'`. This displays order totals using the euro symbol (€) with Polish number conventions, matching the admin panel's existing EUR amounts.

## Final message

I changed the price formatting function in `orders-list.ts` to pass `'EUR'` as the currency argument instead of relying on the default `'PLN'`. This displays order totals using the euro symbol (€) with Polish number conventions, matching the admin panel's existing EUR amounts.
