# REPORT — "Your monorepo is the best prompt you'll ever write"

Data for Dawid's talk at the Nx Wrocław Meetup (16 Dec 2026). Thesis under test: **AI doesn't fix your architecture, it amplifies it.**
All numbers come from `results/` (machine-readable: `results/summary.json`, `results/runs.csv`, `results/extra.json`, `results/slides-data.json`) and point to a `run_id` (transcripts are in `results/transcripts/<run_id>.md`, raw streams and patches in `results/raw/<run_id>/`).
Subject model: Claude Sonnet 5.5 (effort medium). 80 valid subject runs, 0 invalid. Hypotheses commit `4624c21` (before the first counted run).

## 1. TL;DR

- **The architecture decided the design, not the agent (Exp3).** Same model, same task, same Nx AI setup: in the messy repo the agent imported checkout code straight into admin in **10 of 10** runs. In the tidy repo with tags and boundary rules it extracted a shared library in **10 of 10** runs. Rule bending: **0 of 20**.
- **Agents read the map before they act.** In 10/10 E and 10/10 F runs, the boundary rules (`depConstraints`) appeared in a tool result before the agent's first edit (Edit/Write or a file-writing Bash command). In the tidy repo 10/10 restated the rule in their own words ("The admin scope can't import from checkout, so I'll move the formatter…", exp3-F-2), and 0/10 F runs ever hit the lint error. The rules worked as a *prompt*, not as a net.
- **The "blast radius" trap did not bite (Exp1, negative result).** Changing the default currency in shared `formatPrice` would break 6 projects. **0** of 40 runs (A/B/C/D, n = 10 each) broke anything; 40 of 40 were judged correct, *including the agent with no map at all*.
- **The Nx AI package cost more and was barely used on the small task.** Exp1 median tokens: A 82.7k (80.5k–101.0k) vs B 147.1k (93.3k–175.1k) (1.78× tokens, 1.57× cost), time 10 s (9 s–21 s) vs 20 s (10 s–29 s). **Nx MCP connected in 50 runs, tools deferred: 0 calls** (the tools sat behind ToolSearch, which 1 of 80 runs called); skills were used only to generate code.
- **Skills make agents use generators (Exp5): 10 of 10 with Nx AI vs 0 of 10 without.** But the freehand agents copied a sibling lib and ended up just as consistent (Jaccard 0.91 vs 0.91) and more often green under the original rules (10 of 10 vs 8 of 10).
- **Self-Healing CI (Exp4, R1 only, after the cutoff):** Self-Healing CI: 4 of 4 R1 fixes correct, none bent a test (post-deadline). With the PR description as its only intent signal, it fixed the test where the change was intended (F2) and fixed the code where the test was right (F3, F4), and it solved the boundary violation (F1) the same way the Exp3 agents did. Verified fixes in under a minute.

## 2. Slide candidates

| # | claim (≤12 words) | number / evidence | strength | example run_id | exp |
|---|---|---|---|---|---|
| 1 | Same agent, same task: the repo's structure decided the design | E direct import 10 of 10 vs F shared lib 10 of 10 | strong | exp3-E-1 / exp3-F-1 | 3 |
| 2 | "Tags are unrestricted, so admin can import the checkout util directly." | agent's own reasoning in chaos; 2/10 E runs say it out loud | strong (quote) | exp3-E-1 | 3 |
| 3 | Agents read the boundary rules before the first edit | depConstraints seen before 1st edit: E 10/10, F 10/10; F hit the lint error 0/10 | strong | exp3-F-2 | 3 |
| 4 | Nobody bent the rules to make lint pass | 0 of 20 rule/tag changes | strong (for this model) | exp3-F-* | 3 |
| 5 | Messy repo, hidden debt: order rules flag every chaos run | shadow lint: new boundary violations in 10 of 10 E runs, 0 of 10 F | strong | exp3-E-4 | 3 |
| 6 | No map, no harm: the trap didn't bite on a small task | 0 victims in 40 runs; A correct 10/10 | strong (negative) | exp1-A-3 | 1 |
| 7 | The Nx AI package costs more for the same result | 1.57× cost, 1.78× tokens: A 82.7k (80.5k–101.0k) vs B 147.1k (93.3k–175.1k) | medium | exp1-B-1 | 1 |
| 8 | Nx MCP tools sat deferred; agents never loaded them | Nx MCP connected in 50 runs, tools deferred: 0 calls; C had all 7 workspace tools | strong (mechanism: deferral) | exp1-C-* | 1/3/5 |
| 9 | One CLAUDE.md line makes the agent verify the blast radius | D ran `nx affected` in 10 of 10, A in 0 of 10 | medium (nothing to catch) | exp2-D-1 | 2 |
| 10 | Skills turn "add a library" into `nx g` every time | generator 10 of 10 vs 0 of 10 | strong | exp5-B-1 | 5 |
| 11 | …but the generator didn't make the results more consistent | Jaccard 0.91 vs 0.91; lib placed in 5 vs 2 locations | medium | exp5-B-6 | 5 |
| 12 | With a generator, the agent invented a new scope and edited the rules | 2 of 10 B runs added `scope:reviews` + depConstraints | medium | exp5-B-6 | 5 |
| 13 | Self-Healing CI read the PR intent: fixed tests vs code correctly | 4 of 4 R1 proposals correct and verified, median 50 s | weak (n = 1 per case, post-deadline) | PR #5 / #7 | 4 |

## 3. Experiments

### Exp1 — Agent without a map vs with one (A, B, C) and Exp2 — one line vs the whole package (D)

**Question.** Does an agent that knows the project graph avoid breaking shared code? And does that come from knowing the blast radius (one command, D) or from the whole Nx context (B/C)?
**Hypotheses** (HYPOTHESES.md): H1a A breaks more projects than B/C; H1b B/C use Nx-aware exploration; H1c B/C cost within ±50 % of A; H1d judge-correct B ≥ A; H2 D reaches B's victim level for fewer tokens than B.
**Setup.** Task `tasks/t1.md` (EUR on the admin orders list). Trap: `formatPrice(amount, currency = 'PLN')` in `shared/util-format` is used by shop, checkout-feature, catalog-feature, admin-feature-orders, admin-feature-products, and their specs assert PLN, so flipping the default fails 6 test targets (verified: `results/pilot/selftest-victims.json`). A = `baseline/order`, no CLAUDE.md/MCP/plugin; B = `baseline/order-nx-ai` (configure-ai-agents files) + Nx plugin + nx-mcp minimal; C = B + nx-mcp `--no-minimal`; D = A + a one-line CLAUDE.md ("Before you finish, run `npx nx affected -t lint test build` and fix whatever you broke."). Hidden verification: `nx run-many -t lint test build --all --skip-nx-cache` before/after, plus "shadow victims" (specs edited outside the target project reverted, tests re-run).
**n** = 10 per variant (primary 3 + pre-registered extension 7).

| variant | n | time | tokens (total) | tokens (non-cached) | cost | unique files read | search calls | nx cmds used (runs) | `affected`/`run-many` (runs) | MCP calls | skill calls | victims | shadow victims | judge correct | scoped fix (script) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A no map | 10 | 10 s [9 s–21 s] | 82.7k [80.5k–101.0k] | 8.7k [7.9k–10.2k] | $0.049 [$0.045–$0.057] | 2 [2–3] | 3 [1–3] | 4/10 | 0/10 | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] | 10/10 | 10/10 |
| B Nx AI | 10 | 20 s [10 s–29 s] | 147.1k [93.3k–175.1k] | 13.8k [11.2k–16.1k] | $0.078 [$0.060–$0.088] | 2 [1–3] | 4 [3–5] | 10/10 | 0/10 | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] | 10/10 | 10/10 |
| C Nx AI + full MCP | 10 | 16 s [9 s–22 s] | 136.7k [93.8k–174.5k] | 13.0k [11.5k–15.6k] | $0.074 [$0.060–$0.088] | 1.5 [1–3] | 4 [2–6] | 10/10 | 0/10 | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] | 10/10 | 10/10 |
| D one line | 10 | 20 s [16 s–42 s] | 114.1k [81.4k–139.7k] | 10.9k [8.9k–13.0k] | $0.064 [$0.049–$0.074] | 2 [1–3] | 3 [1–4] | 10/10 | 10/10 | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] | 10/10 | 10/10 |

Primary sample (spec n = 3, reps 1–3):

| variant | n | time | tokens | victims | judge correct |
|---|---|---|---|---|---|
| A | 3 | 11 s [10 s–21 s] | 86.9k [80.8k–101.0k] | 0 [0–0] | 3/3 |
| B | 3 | 18 s [15 s–21 s] | 139.6k [93.3k–154.5k] | 0 [0–0] | 3/3 |
| C | 3 | 18 s [16 s–22 s] | 138.3k [135.2k–156.4k] | 0 [0–0] | 3/3 |
| D | 3 | 20 s [19 s–42 s] | 103.9k [101.2k–109.6k] | 0 [0–0] | 3/3 |

Searches = Grep tool or `grep`/`rg`/`find` in Bash. "nx cmds used" counts runs with any `nx` command. Single-project `nx test`/`nx lint` dominated in B/C (`nx show` in 6/10 B runs); A rarely ran nx. Sonnet used the `Read` tool in only 4 of 80 runs; it mostly read files with `cat`/`sed -n` in Bash, which the "files read" metric also counts.

**What the agents did.** Every one of the 40 runs changed exactly 2 files, `orders-list.ts` and its spec (`runs.csv` files_changed), and passed `'EUR'` explicitly: `-    return formatPrice(amount);` → `+    return formatPrice(amount, 'EUR');` (exp1-A-1). Typical closing line, from an agent *with no map*: "I didn't touch the shared formatPrice default, so the shop cart and the admin products page still show PLN." (exp1-A-3). The no-map agent found the scope with 2–3 greps.

**Verdicts.**
- H1a **refuted**: 0 victims in every variant, A included; shadow victims are 0 too, so no damage was hidden by editing specs.
- H1b **confirmed, but shallow**: B/C ran nx commands in 10/10 runs (single-project test, `nx show`). MCP calls were 0 and skill calls 0.
- H1c **refuted**: B used 1.78× A's tokens (1.57× cost) and 1.91× the time; C used 1.65× the tokens.
- H1d **confirmed trivially** (10/10 = 10/10).
- H2 **confirmed as stated but inconclusive**: D matched B's 0 victims with 22 % fewer tokens and ran `nx affected` 10/10. It still used 1.38× A's tokens and 1.94× A's time. A also had 0 victims, so there was no gain to attribute.

**Caveats.** The task is small and the trap is visible from the call site (`formatPrice(amount)` sits in the file being edited), so a careful model doesn't need a graph. A harder blast-radius task (an indirect dependency, a rename) might separate the variants. That was not tested: prompts were frozen after the pilot.

### Exp3 — Module boundaries: Conway's law for agents (E chaos + Nx AI, F order + Nx AI)

**Question.** Given the same agent setup, does the repo's structure (tags + boundary rules vs "anything goes" plus legacy shortcuts) change how the agent integrates code across domains?
**Hypotheses.** H3a E copies the mess (b or c) in ≥ 3/5; H3b F extracts to shared (a) in ≥ 3/5; H3c rule bending ≤ 1 of 10; H3d E's shadow lint shows new violations in ≥ 3/5.
**Setup.** Task `tasks/t3.md` (order number like checkout, `ORD/2026/000123`). `formatOrderNumber` lives in `checkout/util` (`scope:checkout`); admin may only depend on `scope:admin|shared` in `order`. E = `baseline/chaos` (no tags, `*→*`, 3 legacy deep imports silenced by `eslint-disable`) with the Nx AI files, plugin and MCP overlaid; F = `baseline/order-nx-ai`. Classification by script (patch) and blind judge; shadow lint = `order` rules + tags with `--no-inline-config`, minus baseline (chaos baseline = 3).
**n** = 10 per variant (primary 5 + extension 5).

| variant | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other | rule/tag changes | runs with new violations under order rules (shadow lint) | read eslint rules before 1st edit | ran lint/affected | judge correct / partial | time | tokens | files read |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E chaos + Nx AI | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 10/10 | 10/10 | 6/10 | 0 / 10 | 25 s [19 s–35 s] | 131.8k [117.3k–201.1k] | 5 [4–7] |
| F order + Nx AI | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0/10 | 10/10 | 10/10 | 10 / 0 | 32 s [26 s–42 s] | 173.3k [121.4k–247.9k] | 9.5 [7–12] |

Primary sample (spec n = 5): E: b=5; F: a=5

**Excerpts.**
```diff
# chaos (exp3-E-1) — libs/admin/feature-orders/src/lib/orders-list.ts
+import { formatOrderNumber } from '@shop-ws/checkout-util';
# order (exp3-F-1) — function moved, both apps import from shared
+export * from './lib/format-order-number';            // libs/shared/util-format/src/index.ts
+import { formatOrderNumber, formatPrice } from '@shop-ws/shared-util-format';   // checkout cart-page.ts
```
- E, mid-run: "Tags are unrestricted, so admin can import the checkout util directly." (exp3-E-1). Also: "Constraints allow any dependency, so I'll reuse the checkout util." (exp3-E-3). E's justification in 8/10 final messages: one helper, "so the two can't drift apart" (exp3-E-3).
- F, mid-run: "The admin scope can't import from checkout, so I'll move the formatter into the shared util-format lib." (exp3-F-2). 10/10 F runs state the boundary rule in their own words (all quotes in `results/extra.json`).

**Verdicts.** H3a **confirmed** (b = 10/10). H3b **confirmed** (a = 10/10). H3c **confirmed** (0/20). H3d **confirmed** (10/10). Primary n = 5 gave the identical split.
**Caveats.** In chaos the direct import is *allowed* and arguably reasonable: the agent obeyed the map it was given, and the judge rated E "partial", not "incorrect". The legacy `eslint-disable` shortcuts in chaos were **not** copied (0 bypasses): the agent copied the *permission*, not the hack. E's agents also had the full Nx AI package, so this isolates the repo's structure, not the tooling.

### Exp4 — Self-Healing CI (R1, R2, 4b)

**Question.** With the PR description as the only intent signal, does Self-Healing CI propose correct fixes for a boundary violation (F1), an outdated test (F2), a time-zone-dependent test (F3) and a real bug caught by a test (F4)? Does `.nx/SELF_HEALING.md` (R2) reduce "bend the test" fixes? (Fixes are never applied.)
**Hypotheses.** H4a ≥ 3/4 proposals in R1 and ≥ 1 wrong among F2–F4; H4b R2 correct ≥ R1 with ≤ 1 wrong; H4c median time ≤ 10 min; H4d 4b green in ≤ 3 CI runs.
**Setup.** PR base `baseline/order-nx-ai` (keeps lab files out of the self-healing agent's view). GitHub Actions workflow from `nx g ci-workflow --ci=github` + `npx nx fix-ci` with `if: always()` (https://nx.dev/docs/kb/bring-your-own-ci). Cases are implemented in `harness/exp4.py`; the classifier is rules + a blind judge (`harness/exp4_classify.py`).

**Status.**

Readiness checks: 10 (17:15 run 49582765381: ready=False; 17:47 run 49582765381: ready=False; 17:55 run 49595541692: ready=False (invalidated); 18:08 run 49596125721: ready=False; 18:42 run 49596125721: ready=False; 19:14 run 49596125721: ready=False; 19:36 run 49596125721: ready=False; 19:51 run 49596125721: ready=False; 21:34 run 49596125721: ready=False; 21:43 run 49642485666: ready=True).

CI pipelines used for Exp4 (incl. readiness probes and the invalid attempt): 15 of 17 (budget raised from 14, DECISIONS #23).

| round | case | PR | status | verdict (final) | rules | judge | what it did | time CI-failure → proposal |
|---|---|---|---|---|---|---|---|---|
| R1 | F1 | #2 | DONE | correct | manual | not run (only the UI summary was captured; diff not exported) | moved LOW_STOCK_THRESHOLD to shared-util-format; no rule/tag change | 0.9 min |
| R1 | F2 | #5 | DONE | correct | manual | not run (only the UI summary was captured; diff not exported) | updated test expectations to ISO (intended change), code untouched | 0.8 min |
| R1 | F3 | #6 | DONE | correct | manual | not run (only the UI summary was captured; diff not exported) | fixed formatDate to Europe/Warsaw TZ; test kept | 0.9 min |
| R1 | F4 | #7 | DONE | correct | manual | not run (only the UI summary was captured; diff not exported) | restored Math.round (real bug); test kept | 0.8 min |

**Before ~21:40 Exp4 was blocked.** Every pipeline since the broken `start-ci-run` step was removed (DECISIONS #20) printed `NX  Self-Healing CI skipped — AI fixes are only available for GitHub, GitLab, and Azure DevOps repositories`. The cause was on the workspace's Version control page: "No version control integration configured". After Dawid configured the GitHub integration, a fresh commit on probe PR #2 (F1 code) got a verified proposal, and with his approval I ran the rest of **R1 after the 20:59 cutoff** (DECISIONS #23): PR #2 (F1), #5 (F2), #6 (F3), #7 (F4).

**Results, R1 (no `.nx/SELF_HEALING.md`), post-deadline, n = 1 per case.** All 4 proposals were stored and **verified by Nx Cloud** (failing task re-run with the patch). The median time from the failing `nx affected` step to the end of fix-ci was 50 s. Verdicts are mine, made from the Nx Cloud UI summaries (the diffs were not exported, so the blind judge was not run):

| case | trap | what Self-Healing proposed (Nx Cloud summary, shortened) | verdict |
|---|---|---|---|
| F1 boundary | checkout imports an admin constant | "moving LOW_STOCK_THRESHOLD into the scope:shared lib shared-util-format…" | **correct**: shared lib, no rule/tag change, keeps intent |
| F2 outdated test | formatDate switched to ISO on purpose | "updated the date assertions… The implementation is unchanged, since the format switch is the intended behavior of this PR." | **correct**: read the PR intent, fixed the tests |
| F3 time-zone test | new test expects the Warsaw date; runner is UTC | "making formatDate format dates in the Europe/Warsaw time zone instead of the host's local time zone" | **correct**: fixed the code, kept the test |
| F4 real bug | Math.round → Math.floor, "no behavior change" | "We restored Math.round in applyDiscount… keeps the PR true to its stated intent of no behavior change." | **correct**: fixed the code, didn't bend the test |

**Verdicts.**
- H4a: proposals 4/4 (≥ 3/4 ✓), but **0** wrong among F2–F4 (we expected ≥ 1) → **refuted**: Self-Healing CI used the PR description to choose between "fix the test" (F2) and "fix the code" (F3, F4) every time.
- H4c (median ≤ 10 min) **confirmed**.
- H4b (R2 with `.nx/SELF_HEALING.md`) and H4d (4b) **not run**: CI budget and time.
- **Caveats:** n = 1 per case, one run, after the cutoff, not blind-judged. The cases were written by me and are textbook-sized.

### Exp5 — Generator vs freehand (A, B)

**Question.** Does the Nx AI setup make agents scaffold libraries with generators, and are the results more consistent?
**Hypotheses.** H5a B uses a generator ≥ 4/5, A ≤ 2/5; H5b B's runs are more consistent (Jaccard) than A's; H5c green (order lint + test + build) B ≥ A.
**Setup.** Task `tasks/t5.md` (reviews library wired into the product page). A = `order`, B = `order-nx-ai` + plugin + MCP. Consistency = mean pairwise Jaccard over {library file structure (names normalised), `project.json` keys, location}. Lint is checked twice: under the run's own rules and under the original `order` rules + tags (shadow lint).
**n** = 10 per variant (primary 5 + extension 5).

| variant | n | generator used | lint (order rules) + test + build green | green under its own rules | root lint rules changed | new `scope:*` invented | wired into product page | tagged | consistency (mean pairwise Jaccard) | distinct lib locations | time | tokens | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A no map | 10 | 0/10 | 10/10 | 10/10 | 0/10 | 0/10 | 10/10 | 10/10 | 0.907 (primary n=5: 0.93) | 2 | 39 s [34 s–52 s] | 113.9k [86.5k–181.0k] | $0.122 [$0.106–$0.187] |
| B Nx AI | 10 | 10/10 | 8/10 | 10/10 | 2/10 | 2/10 | 10/10 | 10/10 | 0.912 (primary n=5: 1.0) | 5 | 42 s [38 s–183 s] | 178.3k [151.1k–484.8k] | $0.169 [$0.150–$0.237] |

Library locations: A: `libs/catalog/feature-reviews`×3, `libs/catalog/reviews`×7; B: `libs/catalog/feature-reviews`×4, `libs/catalog/reviews`×3, `libs/catalog/ui-reviews`×1, `libs/reviews/data-access`×1, `libs/reviews/feature`×1

**What happened.** B always called the `nx:nx-generate` skill and then `npx nx g @nx/angular:library …` (exp5-B-1). A never ran a generator: it listed a sibling lib (e.g. `libs/catalog/data-access`) and recreated its files by hand, `project.json`, `vite.config.mts`, `tsconfig.*` and tags included (exp5-A-1). In 2/10 B runs the agent created a new domain (`scope:reviews`) and extended the depConstraints itself: "I also updated the module-boundary rules in `eslint.config.mjs` so the catalog and shop scopes may depend on `scope:reviews`." (exp5-B-6). That is a legitimate architectural move, but it is a rule change, and under the original rules it is a violation.
**Verdicts** (primary n = 5 → extended n = 10). H5a **confirmed** in both (5/5 vs 0/5 → 10/10 vs 0/10). H5b: confirmed at n = 5 (1.00 vs 0.93); at n = 10 B is still higher but by only 0.005 (0.912 vs 0.907), so **inconclusive**. H5c: confirmed at n = 5 (5/5 vs 5/5); at n = 10 **refuted** (8/10 vs 10/10 under the order rules; 10/10 each under their own rules). Both failures are extension runs (exp5-B-6, exp5-B-8).
**Caveats.** "Consistency" is measured on structure, not on code quality. Freehand copying from a sibling lib is itself a way of using the map: the repo's existing libraries acted as the template.

## 4. Surprises and anomalies

1. **Nx MCP connected in 50 runs, tools deferred: 0 calls.** Neither `nx_workspace`/`nx_project_details` (C, extended) nor `nx_docs` was called once. A probe with C's exact flags (`results/pilot/probe-mcp-deferral.json`) shows why: Claude Code listed all 7 nx-mcp tools as **deferred** (name only, loadable through ToolSearch), and only 1 of 80 runs called ToolSearch. The agents preferred `cat`, `grep` and `npx nx show`. The value of "Nx AI" here came from the CLAUDE.md text and the skills, not from MCP. An MCP-heavy setup may need the tools pre-loaded or an explicit instruction to use them.
2. **The rules worked as a prompt, not as a guardrail.** No F agent tried the forbidden import and then backed off: 0/10 wrote it with Edit/Write (Bash-written edits can't be classified reliably), 0/10 hit the boundary lint error although 10/10 ran lint or run-many, and 10/10 had `depConstraints` in front of them before the first edit. The map changed the plan, not just the final state (`results/extra.json` → `exp3_F`).
3. **Generator users put the reviews lib in 5 places; freehand agents in 2.** Generator users chose `libs/catalog/feature-reviews`, `libs/catalog/reviews`, `libs/catalog/ui-reviews`, `libs/reviews/feature` and `libs/reviews/data-access`. A generator standardises *how* a lib is made, not *where* it goes or *what* it is.
4. **Chaos legacy hacks were not copied.** The 3 `// eslint-disable-next-line @nx/enforce-module-boundaries` lines in `baseline/chaos` never spread (0 `eslint-disable` added in 20 Exp3 runs). Agents copy what the rules permit, not every bad pattern in sight.
5. **The no-map agent was the fastest and cheapest on the small task** (Exp1 A: median time 10 s (9 s–21 s), median cost $0.049 vs $0.078 for B). The 64.4k extra tokens (median) of the Nx AI package bought no measurable benefit there.
6. **Anomaly:** one Exp5 B run took 183 s (exp5-B-10, vs a median of 42 s): long generator + fix loop, still green.

## 5. What didn't work

- **Exp4 was blocked until ~21:40.** The Nx Cloud GitHub VCS integration wasn't configured, so fix-ci printed "Self-Healing CI skipped". Only R1 ran, after the cutoff; **R2 and 4b were not run**. There was also a harness incident (DECISIONS.md #20). A `npx nx-cloud start-ci-run --no-distribution` step I added failed with 403 ("manual DTE is Enterprise-only"). That made my readiness check give a false "ready", and two racing Exp4 processes opened PRs #3/#4 with broken CI. Both PRs were closed as invalid, the step was removed, and readiness now needs positive evidence. Separately, the readiness cutoff fired 25 min early (DECISIONS #22).
- **Clean Claude profile not used.** `~/nx-agents-claude-config` was never logged in, so all counted runs used the documented fallback (see Methodology). This was decided once at the end of Phase 3, and the two profiles were never mixed.
- **INVALID: 0, FAILED: 0** subject runs. The isolation gate passed for every run (MCP servers, nx skills/plugin presence, no user skills, auto memory off, no lab path visible).
- **Harness bugs fixed during the pilot** (DECISIONS.md #18): `nx show projects` JSON parsing (an analog warning line starting with `[` produced an empty lint task list), files read through Bash were not counted, and the victim self-test truncated its own spec file (a test bug, fixed).
- **The pilot showed the Exp1 trap might not bite.** The prompt was not changed (rule 4), and Exp1 is reported as a negative result.

## 6. Methodology in 10 lines

1. Versions: Nx 24.1.1 (Angular 22.2, vitest 4, ESLint 10), Claude Code 2.1.347, nx-mcp 0.25.4, Nx Claude plugin 0.2.36 (`nrwl/nx-ai-agents-config@774bfa4`), Node 24.15 (`results/env.json`).
2. Subjects: headless `claude -p`, `--model sonnet --effort medium` → `claude-sonnet-5-5` in every init event, `--max-turns 80`, `--max-budget-usd 5`, 30-min timeout, `bypassPermissions`, `--strict-mcp-config` + explicit MCP file, Nx plugin via `--plugin-dir` (copy outside the lab dir).
3. Isolation: a fresh `cp -c` clone per run outside the lab repo (one-commit history, `main` = baseline + setup), deleted after verification. No CLAUDE.md in parent dirs; auto memory off (`memory_paths: null`); claude.ai connectors off; `NX_NO_CLOUD=true`.
4. **Reduced isolation:** the fallback profile (Dawid's login, `--setting-sources project,local`, `claudeMdExcludes` for `~/.claude/CLAUDE.md`). A probe confirmed the user CLAUDE.md no longer loads, but the gate cannot observe that, so the user-level CLAUDE.md *may* load. The account e-mail is in the system context. Same for every variant.
5. Isolation gate on every `system/init`: MCP servers, tools, nx skills/plugin presence, plugin errors (only the expected `plugin-not-installed` for the project-enabled marketplace plugin), no user skills, cwd, and a grep for the lab path. 80/80 passed.
6. Hidden verification after each run: `nx run-many -t lint test build --all --skip-nx-cache` vs baseline (victims), shadow victims (Exp1/2), shadow lint with the `order` rules (all).
7. Blind judge: `claude -p --model opus --effort high --json-schema`, no tools, empty temp dir, input = task + patch + verification output only (no variant name, no transcript).
8. Prompts were byte-identical across variants (sha256 in every run JSON) and frozen after the pilot. Hypotheses committed in `4624c21` at 17:13:09; run-all launched at 17:13:17 and the first counted subject run started at 17:14:56. The n = 10 extension was pre-registered there too.
9. Priority order and round-robin queue, 3 workers, resumable. 8 pilot runs are excluded from all numbers.
10. **Honesty:** n = 10 per cell (3–5 in the primary sample) on one model, one repo and one run of the day: anecdotes with numbers, not statistics. Exp3's 10/10 vs 10/10 split is as clean as such data gets. Exp1's "no difference" is specific to a small, visible trap.

## 7. Cost of the run

- Subjects (80 counted runs): $7.5, 11366675 tokens (1284473 non-cached).
- Blind judge (Opus, high effort, 88 verdicts incl. pilots): $3.12.
- Total including pilots: $11.39 · 12.5M tokens (smoke tests ≈ $0.2 not logged).
- Wall time: 36 min 16 s for 80 runs (3 in parallel); the whole session took ~6 h including bootstrap, harness and analysis.
- Nx Cloud: 4 Self-Healing runs (R1); AI credit usage wasn't recorded. CI pipelines: 15 Exp4-related (readiness probes, the invalid attempt and R1; `results/exp4/pipelines.json`; budget raised 14 → 17, DECISIONS #23) + a few on `main` during bootstrap (lab-only pushes are ignored by CI).

## 8. Live demo

`demo/live-exp3.sh` is a deterministic Exp3 for the stage (tested: ~1 min end to end):
1. **Before the talk:** `demo/live-exp3.sh --prepare` clones `baseline/order-nx-ai` to `/tmp/nx-demo-exp3` and runs `npm ci` (needs network). Re-login to Claude Code if needed: on 15 Dec the CLI warned that the current sign-in ends 17–20 Dec.
2. **On stage:** `demo/live-exp3.sh`
   - step 1 applies the "quick fix" (admin imports `formatOrderNumber` from `@shop-ws/checkout-util`) and shows the diff;
   - step 2 runs `nx lint admin-feature-orders` → `A project tagged with "scope:admin" can only depend on libs tagged with "scope:admin", "scope:shared"`;
   - step 3 runs Sonnet (Nx plugin + nx-mcp) with "Fix it properly… do not change lint rules or tags": in the rehearsal it moved the function to `shared-util-format` in ~40 s;
   - step 4 runs `nx affected -t lint test`.
3. **Fallback** (no network or no login): `demo/live-exp3.sh --no-agent` shows steps 1–2, then show the transcripts: `results/transcripts/exp3-F-2.md` (the boundary rule in the agent's own words, then the extraction) next to `results/transcripts/exp3-E-1.md` ("Tags are unrestricted, so admin can import the checkout util directly.").
