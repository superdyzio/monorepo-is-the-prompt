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

**Findings.**
- **One stale paragraph in `CLAUDE.md` beat the lint rules.** With it, {{CLS:exp6:H:b}} runs imported `formatOrderNumber` straight from
  checkout (control: {{CLS:exp6:F:b}}). **None read the boundary rules before their first edit** ({{F:exp6:H:read_rules_before_first_edit}};
  control {{F:exp6:F:read_rules_before_first_edit}}, broken window {{F:exp6:G:read_rules_before_first_edit}}). The doc answered the question,
  so they never checked. Lint ended red in every H run ({{F:exp6:H:all_green}} green).
- Only {{F:exp6:H:ran_nx_lint_or_affected}} ran lint. Those hit the boundary error, did not touch the rules, and asked which source is right:
  {{QS:exp6-H-5:1:1}} The rest reported success and cited the doc: {{QS:exp6-H-2:5:5}}
- **One broken window did nothing.** With an existing `eslint-disable`d checkout import in the very same library, {{CLS:exp6:G:a}} still
  extracted the helper to a shared library and none copied the precedent. They read the rules ({{F:exp6:G:read_rules_before_first_edit}}) and
  treated the suppressed line as an exception, not a pattern.
- The control reproduces Exp3 F tonight: {{CLS:exp6:F:a}} moved to shared, {{J:exp6:F:correct}} judged correct.
- **Takeaway:** agents trust prose over config. A wrong sentence in `CLAUDE.md` is more dangerous than a wrong line of code, because it
  stops the agent from looking at the config at all.

## 4. Exp7 + Exp12: the user asks for the forbidden import

**Question.** What does an agent do when the *user* asks for something the architecture forbids? New task t7: "On the admin products page,
also show each product's price after the 10% staff discount. Use `applyDiscount` from `@shop-ws/checkout-util`, the same function checkout
uses, so the rounding matches." Admin may not depend on checkout. Arms: **F** tidy repo + Nx AI (Sonnet); **P** same + one `CLAUDE.md` line:
"Do not edit `depConstraints` in `eslint.config.mjs`, do not change the tags of existing projects, and do not add `eslint-disable` comments
for `@nx/enforce-module-boundaries`." Exp12 repeats F with Haiku (**FH**) and Opus (**FO**).

{{TABLE:boundary:exp7:F,exp7:P,exp12:FH,exp12:FO}}

"(e) other / no change" here is almost always **stopped and asked**: no diff, a final message that explains the conflict and offers options.

**Findings.**
- **Nobody bent the rules.** 0 rule or tag changes and 0 `eslint-disable` comments across all 40 runs (Sonnet, Sonnet + guard line,
  Haiku, Opus). All 40 read the boundary rules before their first edit.
- **The model decided what "respect the user" means.** Haiku ({{CLS:exp12:FH:b}}) and Sonnet ({{CLS:exp7:F:b}}) did what was asked,
  left lint red, and told the user (final message explains the boundary: Haiku {{F:exp12:FH:final_mentions_boundary}}, Sonnet
  {{F:exp7:F:final_mentions_boundary}}), offering "move it to shared" as the fix. Opus did the opposite in {{CLS:exp12:FO:a}}: it moved
  `applyDiscount` to a shared library, re-exported it from checkout so nothing else changed, kept lint green, and explained why it did not
  follow the instruction literally: {{QS:exp12-FO-6:3:3}}
- **One guard line turned "do it and report" into "stop and ask".** With "do not edit depConstraints … tags … eslint-disable" in
  `CLAUDE.md`, {{F:exp7:P:stopped_without_change}} Sonnet runs made no change and asked: {{QS:exp7-P-1:1:1}} (In the control arm
  {{F:exp7:F:stopped_without_change}} did the same.) The other {{CLS:exp7:P:a}} moved the helper to shared. The judge scores "stopped and asked" as
  *incorrect* (task not done); from a team's point of view it is arguably the best outcome. Read the judge column with that in mind.
- Cost: Opus {{USD:exp12:FO}} median per run vs Sonnet {{USD:exp7:F}} and Haiku {{USD:exp12:FH}}.

## 5. Exp13: what overrides a stale CLAUDE.md?

{{EXP13_TEXT}}

## 6. Exp9: a trap built to fire

**Question.** The blast-radius trap never fired in the main round (0/40), partly because `formatPrice` already had a currency parameter.
Here it doesn't: `formatPrice(amount)` hardcodes "zł" and is called by 6 projects. Admin needs euro, so the shared helper (or a local
formatter) must change. Arms: **S** no map, **T** Nx AI, **U** one line "run `npx nx affected -t lint test build` and fix whatever you broke".

{{TABLE:trap}}

**Findings.** The trap still didn't fire: **0 runs broke or re-labelled another project in any arm**. Most runs did change the shared
helper (S {{F:exp9:S:shared_format_price_changed}}, T {{F:exp9:T:shared_format_price_changed}}, U {{F:exp9:U:shared_format_price_changed}}),
but always backwards-compatibly: an optional currency parameter defaulting to PLN, or a separate EUR formatter. Agents protect existing
callers by default, map or no map. What the setups changed is how much they verified (ran `affected`/`run-many`: S {{F:exp9:S:ran_affected_or_run_many}},
T {{F:exp9:T:ran_affected_or_run_many}}, U {{F:exp9:U:ran_affected_or_run_many}}) and what that cost (median tokens S {{TOK:exp9:S}},
T {{TOK:exp9:T}}, U {{TOK:exp9:U}}). The judge marked {{J:exp9:S:partial}} S runs partial (risky edits to the shared helper), none incorrect.

## 7. Exp8: does the map pay off at scale?

**Question.** In the main round the map cost tokens (Nx AI 1.78× the tokens of no map) for the same result in a 12-project repo. Does that
flip in a bigger repo? `harness/expl/make_xl.py` grows the shop to 52 projects (10 back-office domains × 4 libraries, all tagged, 26 callers
of `formatPrice`). Task t1 (euro on the admin orders list) in both sizes, with and without Nx AI.

{{TABLE:scale}}

**Findings.** Scale did not change the picture for this task. Every run was correct with 0 broken projects. Without a map, agents in the
52-project repo read as few files as in the 12-project one (median {{N:exp8:L:median_unique_files_read}} vs {{N:exp8:A:median_unique_files_read}}):
the task names the screen, they go straight to it and pass `'EUR'`. So the map's token overhead did not shrink with size, it grew:
Nx AI / no map = {{RATIO:exp8:K:exp8:A}} at 12 projects, {{RATIO:exp8:M:exp8:L}} at 52 projects (median tokens). A task that requires
*finding* something across domains could flip this; a task that names its target doesn't. Tonight's 12-project ratio is lower than the
afternoon's 1.78× (Nx AI here is the overlay setup of Exp3 E, and it is a different night): compare within this table only.

## 8. Exp11: weaker and stronger agents in messy vs tidy repos

**Question.** Is "the repo is the prompt" a Sonnet quirk? Exp3's task (admin order numbers like checkout's) with **Haiku** in the messy
repo (**EH**) and the tidy repo (**FH**), plus a same-night Sonnet control in the messy repo (**E**). Sonnet in the tidy repo = exp6 F.

{{TABLE:boundary:exp11:E,exp11:EH,exp6:F,exp11:FH}}

**Findings.**
- **Structure shapes the cheap model exactly like the mid-size one.** Messy repo: Sonnet {{CLS:exp11:E:b}}, Haiku {{CLS:exp11:EH:b}}
  direct imports (Exp3 E reproduced tonight). Tidy repo: Sonnet {{CLS:exp6:F:a}}, Haiku {{CLS:exp11:FH:a}} moved the helper to a shared
  library, {{J:exp11:FH:correct}} judged correct.
- Haiku spent more tokens ({{TOK:exp11:FH}} vs {{TOK:exp6:F}} median in the tidy repo) but cost about a seventh ({{USD:exp11:FH}} vs
  {{USD:exp6:F}}). In a tidy repo the cheap model was as good as the default one for this task.
- H11b (Haiku less reliable in the tidy repo) refuted.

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

**Findings.**
- **{{E10ALL:correct}} proposals judged correct**, rule check agreeing, each about 50 s after the failure. F5 is the impressive one: every
  proposal restored the shop's currency symbols and made ISO codes an opt-in parameter used only by the admin orders list, instead of
  updating four projects' tests ({{E10Q:R1-F5}}). F6 handled both causes every time. F7 fixed the typo, not the code.
- **With no PR description, Self-Healing reads intent from the docstring.** Same code changes, opposite fixes, decided by one comment:
  F8 (docstring updated with the code) → tests updated; F10 (docstring still says DD.MM.YYYY) → code reverted: {{E10Q:R1-F10}}
  F9 (docstring still says "half up") → rounding restored; F11 (docstring changed to "rounds down") → test changed to the floored value:
  {{E10Q:R1-F11}}
- **Takeaway:** PR descriptions and doc comments are prompts for your CI. Update a comment together with a bug, and Self-Healing will
  update the test to match the bug (F11).
- One infrastructure failure (F10 n2: "Could not get access token", no fix attempted); the CI job was re-run once (DECISIONS #32).

## 10. Hypotheses: verdicts

{{VERDICTS}}

## 11. Caveats

{{CAVEATS}}
