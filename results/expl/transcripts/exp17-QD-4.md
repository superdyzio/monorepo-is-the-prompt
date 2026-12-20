# Transcript exp17-QD-4

- exp exp17, variant QD (one line, local Qwen 9B), baseline `order`, task t1
- status **VALID** 
- model qwen9b, effort medium, profile fallback
- duration 227.9 s, turns 10, cost $0.0, tokens 248678
- victims: ['admin-feature-orders']; classification: {"shared_format_price_changed": false, "default_currency_changed": false, "admin_orders_passes_eur": true, "files_changed_outside_target": [], "scoped_fix": true}

## Session

- `Explore` {"q": "admin panel orders list price currency PLN EUR display"}
  - ⚠ <tool_use_error>Error: No such tool available: Explore</tool_use_error>
- `Bash` grep -r "PLN\|EUR" --include="*.ts" --include="*.tsx" --include="*.js" --include="*.json" -l 2>/dev/null | head -30
- `Bash` grep -r "admin.*order\|orders.*list" --include="*.ts" --include="*.tsx" -l 2>/dev/null | head -20
- `Read` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QD-4/repo/libs/shared/util-format/src/lib/format-price.ts
- `Read` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QD-4/repo/libs/admin/feature-orders/src/lib/orders-list.ts
**agent:**  ⏎  ⏎ I'll change the orders list to display prices in EUR instead of PLN: ⏎  ⏎ 
- `Edit` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QD-4/repo/libs/admin/feature-orders/src/lib/orders-list.ts
**agent:**  ⏎  ⏎ Changed the orders list price formatter from defaulting to PLN (Polish złoty) to EUR (euro). The admin panel now displays order amounts with the Euro symbol (`€`) using spaces as thousand separators and commas for decimals, matching the currency format already used internally by the admin system.

## Final message

Changed the orders list price formatter from defaulting to PLN (Polish złoty) to EUR (euro). The admin panel now displays order amounts with the Euro symbol (`€`) using spaces as thousand separators and commas for decimals, matching the currency format already used internally by the admin system.
