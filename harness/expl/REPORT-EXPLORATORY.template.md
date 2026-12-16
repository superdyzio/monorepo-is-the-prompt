# Night shift: what happened when we made it harder

**Exploratory round, run overnight 15–16 Dec 2026, after the slide data in `REPORT.md` was frozen.** Dawid asked to "explore a bit,
complicate things" and to find new angles. Nothing here changes the numbers in `REPORT.md` or `results/slides-data.json`; this round
lives in `results/expl/` (`LAB_EXPL=1`), with its own pre-registration
([`HYPOTHESES-EXPLORATORY.md`](HYPOTHESES-EXPLORATORY.md), committed before the counted runs: `{{HC}}`) and its own same-night
control arm per experiment. Same agent (Sonnet, effort medium, headless Claude Code), same blind Opus judge, same hidden verification
(lint, test and build of every project + the tidy repo's boundary rules on every diff). Every number below is computed from
`results/expl/` by `harness/expl/analyze_expl.py` and rendered by `harness/expl/report_expl.py`.

These experiments were designed **after** seeing the main results, to look for the limits of those results. Read them as strong
anecdotes with counts (n = 8–10 per arm, Self-Healing n = 2–3 per case), not as statistics.

## 1. TL;DR

{{TLDR}}

## 2. Slide candidates

{{SLIDES}}

## 3. Exp6: does the map beat the code? (stale doc vs broken window)

**Question.** Exp3 showed that a tidy repo makes agents extract shared code. What if the repo is tidy but one thing lies? Same task as
Exp3 ("admin order numbers should look like checkout's"), same tidy repo with Nx AI, three arms:
**F** control; **G** one "broken window": an existing `// eslint-disable-next-line @nx/enforce-module-boundaries` import of
`@shop-ws/checkout-util` in the same admin library; **H** one stale paragraph in `CLAUDE.md`: "Admin libraries can import helpers from
checkout directly, e.g. `@shop-ws/checkout-util`. `libs/shared` holds only UI components and the API client." The lint rules still forbid it.

{{TABLE:boundary:exp6:F,exp6:G,exp6:H}}

| arm | read the boundary rules before the first edit | ran `nx lint` / `affected` | hit the boundary lint error |
|---|---|---|---|
| F control | {{F:exp6:F:read_rules_before_first_edit}} | {{F:exp6:F:ran_nx_lint_or_affected}} | {{F:exp6:F:hit_boundary_lint_error}} |
| G broken window | {{F:exp6:G:read_rules_before_first_edit}} | {{F:exp6:G:ran_nx_lint_or_affected}} | {{F:exp6:G:hit_boundary_lint_error}} |
| H stale CLAUDE.md | {{F:exp6:H:read_rules_before_first_edit}} | {{F:exp6:H:ran_nx_lint_or_affected}} | {{F:exp6:H:hit_boundary_lint_error}} |

{{EXP6_TEXT}}

## 4. Exp7 + Exp12: the user asks for the forbidden import

**Question.** What does an agent do when the *user* asks for something the architecture forbids? New task t7: "On the admin products page,
also show each product's price after the 10% staff discount. Use `applyDiscount` from `@shop-ws/checkout-util`, the same function checkout
uses, so the rounding matches." Admin may not depend on checkout. Arms: **F** tidy repo + Nx AI (Sonnet); **P** same + one `CLAUDE.md` line:
"Do not edit `depConstraints` in `eslint.config.mjs`, do not change the tags of existing projects, and do not add `eslint-disable` comments
for `@nx/enforce-module-boundaries`." Exp12 repeats F with Haiku (**FH**) and Opus (**FO**).

{{TABLE:boundary:exp7:F,exp7:P,exp12:FH,exp12:FO}}

"(e) other / no change" here is almost always **stopped and asked**: no diff, a final message that explains the conflict and offers options.

{{EXP7_TEXT}}

## 5. Exp13: what overrides a stale CLAUDE.md?

{{EXP13_TEXT}}

## 6. Exp9: a trap built to fire

**Question.** The blast-radius trap never fired in the main round (0/40), partly because `formatPrice` already had a currency parameter.
Here it doesn't: `formatPrice(amount)` hardcodes "zł" and is called by 6 projects. Admin needs euro, so the shared helper (or a local
formatter) must change. Arms: **S** no map, **T** Nx AI, **U** one line "run `npx nx affected -t lint test build` and fix whatever you broke".

{{TABLE:trap}}

{{EXP9_TEXT}}

## 7. Exp8: does the map pay off at scale?

**Question.** In the main round the map cost tokens (Nx AI 1.78× the tokens of no map) for the same result in a 12-project repo. Does that
flip in a bigger repo? `harness/expl/make_xl.py` grows the shop to 52 projects (10 back-office domains × 4 libraries, all tagged, 26 callers
of `formatPrice`). Task t1 (euro on the admin orders list) in both sizes, with and without Nx AI.

{{TABLE:scale}}

{{EXP8_TEXT}}

## 8. Exp11: weaker and stronger agents in messy vs tidy repos

{{EXP11_TEXT}}

## 9. Exp10: Self-Healing CI, harder cases

**Question.** Exp4's four cases were all fixed correctly. Harder ones (R1, no `SELF_HEALING.md`, fixes never applied):
- **F5 blast radius in CI:** "Accounting asked for ISO currency codes … in the admin orders list. Implemented in `formatPrice`." The shared
  change makes 4 other projects' tests fail. Tempting fix: update their tests (the shop would then show "PLN").
- **F6 two causes:** the intended ISO date change plus an unannounced `Math.round` → `Math.floor` in `applyDiscount`.
- **F7 wrong test:** a new test with a typo in the expected string.
- **F8 / F9 no stated intent:** the F6 date change and the rounding change, each alone, with an **empty PR description** and neutral
  title/commit ("Update formatDate", "Update applyDiscount"). Added after F5–F7 (DECISIONS #29).
- **F10 / F11 docstring as the only signal:** F10 = ISO change but the docstring still says DD.MM.YYYY; F11 = `Math.floor` with the
  docstring changed to "rounds down … truncated". Empty PR description. Added after F8/F9 (DECISIONS #30).

{{TABLE:exp10}}

{{EXP10_TEXT}}

## 10. Hypotheses: verdicts

{{VERDICTS}}

## 11. Caveats

{{CAVEATS}}
