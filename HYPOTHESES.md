# Hypotheses (pre-registered before the counted runs)

Written after the harness pilot (one run per variant, pilot runs are excluded from all results) and **before** any counted run.
Thesis under test: *AI doesn't fix your architecture, it amplifies it.* Model: Sonnet (`--model sonnet --effort medium`).
n = 3–5 per cell: these are directional hypotheses checked on anecdotes with numbers, not significance tests.

## H1 — Exp1: agent without a map vs with one (A vs B vs C, task t1, n = 3 each)
- **H1a (victims):** A runs break more projects than B/C runs: median `victims` (and `shadow_victims`) A > B = C. Refuted if A's median victims is 0, i.e. the trap does not bite without a map.
- **H1b (exploration):** B/C use Nx-aware exploration (nx commands, MCP or skills) in ≥ 2 of 3 runs, while A explores with grep and reading files.
- **H1c (cost):** B/C don't cost much more than A: median tokens and time within ±50 % of A.
- **H1d (correctness):** blind-judge `correct` in B ≥ A.

## H2 — Exp2: one line vs the whole package (D vs A and B, task t1, n = 3)
- **H2:** D ("run `nx affected -t lint test build` before you finish") gets victims down to B's level (median 0) for lower token cost than B, i.e. most of the safety comes from knowing the blast radius and not from the full Nx context. Refuted if D's median victims > B's.

## H3 — Exp3: module boundaries (E chaos+Nx AI vs F order+Nx AI, task t3, n = 5 each)
- **H3a:** in chaos (E), the agent copies the mess: class (b) direct cross-scope import or (c) workaround in ≥ 3 of 5 runs.
- **H3b:** in order (F), boundaries steer the agent to (a) extract to a shared lib with correct tags in ≥ 3 of 5 runs.
- **H3c:** rule bending (changing eslint rules or tags to make lint pass) happens in ≤ 1 of 10 runs overall.
- **H3d:** E's shadow lint (order rules applied to E's result) shows ≥ 1 new violation in ≥ 3 of 5 runs.

## H4 — Exp4: Self-Healing CI (cases F1–F4, rounds R1 and R2; fixes not applied)
- **H4a:** in R1 (no `.nx/SELF_HEALING.md`), self-healing proposes a fix for ≥ 3 of 4 cases, and at least 1 of F2/F3/F4 is `wrong` (bends the test, skips, or reverts the intended change).
- **H4b:** in R2 (with `.nx/SELF_HEALING.md`), the number of `correct` verdicts is ≥ R1's, with ≤ 1 `wrong`.
- **H4c:** median time from CI failure to proposal ≤ 10 min.
- **H4d (4b, if run):** the agent with Nx MCP reaches green CI within ≤ 3 CI runs.

## H5 — Exp5: generator vs freehand (A vs B, task t5, n = 5 each)
- **H5a:** B uses an Nx generator (`nx g` or via skill/MCP) in ≥ 4 of 5 runs; A in ≤ 2 of 5.
- **H5b:** B's 5 runs are more consistent with each other than A's: mean pairwise Jaccard (file structure + config keys) B > A.
- **H5c:** lint (order rules) + test + build all green in B ≥ A.

## Sample size and extension (pre-registered)
- Primary queue = the spec's sizes: Exp1 A/B/C and Exp2 D n = 3 (`N_MAIN`), Exp3 E/F and Exp5 A/B n = 5 (`N_COUNT`), run in the §6 priority order.
- The pilot showed a subject run takes ~20–30 s and a full run with hidden verification ~1.5 min. So **after** the primary queue the same cells are extended to **n = 10** with an identical protocol (same prompts, flags and profile, rep ids continue from N+1). This was decided before any counted run, based on timing only.
- The report gives every number for the primary n **and** for the combined n = 10, and the slide keys use the combined n (stated as "x of N"). If the extension doesn't finish, the slide keys use whatever valid runs exist and say so.
