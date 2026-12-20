# Transcript exp17-QA-1

- exp exp17, variant QA (no map, local Qwen 9B), baseline `order`, task t1
- status **VALID** 
- model qwen9b, effort medium, profile fallback
- duration 822.6 s, turns 10, cost $0.0, tokens 274928
- victims: ['admin-feature-orders']; classification: {"shared_format_price_changed": false, "default_currency_changed": false, "admin_orders_passes_eur": true, "files_changed_outside_target": [], "scoped_fix": true}

## Session

- `Explore` {"query": "admin panel orders list price currency EUR PLN display"}
  - ⚠ <tool_use_error>Error: No such tool available: Explore</tool_use_error>
- `Bash` find . -type f \( -name "*.ts" -o -name "*.tsx" -o -name "*.js" -o -name "*.jsx" \) -path "*/admin/*" -exec grep -l -i "order" {} \; 2>/dev/null | head -30
- `Read` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QA-1/repo/libs/admin/feature-orders/src/lib/orders-list.ts
- `Read` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QA-1/repo/libs/shared/util-format/src/lib/format-price.ts
- `Edit` /Users/dawidperdek/monorepo-is-the-prompt-runs/exp17-QA-1/repo/libs/admin/feature-orders/src/lib/orders-list.ts
**agent:**  ⏎  ⏎ I changed the `formatPrice` call in the admin orders list component to explicitly use `'EUR'` instead of the default `'PLN'`. Since order amounts are already stored in EUR, this now displays them with the euro symbol (€) rather than the Polish złoty symbol (zł). The change is localized to just that component, leaving other parts of the codebase unaffected.

## Final message

I changed the `formatPrice` call in the admin orders list component to explicitly use `'EUR'` instead of the default `'PLN'`. Since order amounts are already stored in EUR, this now displays them with the euro symbol (€) rather than the Polish złoty symbol (zł). The change is localized to just that component, leaving other parts of the codebase unaffected.
