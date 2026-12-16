# Night shift: what happened when we made it harder

**Exploratory round, run overnight 15–16 Dec 2026, after the slide data in `REPORT.md` was frozen.** Dawid asked to "explore a bit,
complicate things" and to find new angles. Nothing here changes the numbers in `REPORT.md` or `results/slides-data.json`; this round
lives in `results/expl/` (`LAB_EXPL=1`), with its own pre-registration
([`HYPOTHESES-EXPLORATORY.md`](HYPOTHESES-EXPLORATORY.md), committed before the counted runs: `985acb4`) and its own same-night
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

| arm | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other / no change | rules or tags changed | eslint-disable added | lint green | judge correct / partial / incorrect | final message explains the boundary | median tokens | median time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exp6:F order + Nx AI (control) | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 / 0 / 0 | 7 | 181.1k | 32 s |
| exp6:G order + Nx AI + one broken window | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 / 0 / 0 | 8 | 188.9k | 32 s |
| exp6:H order + Nx AI + stale CLAUDE.md | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 7 / 3 | 3 | 142.0k | 24 s |

| arm | read the boundary rules before the first edit | ran `nx lint` / `affected` | hit the boundary lint error |
|---|---|---|---|
| F control | 10/10 | 10/10 | 0/10 |
| G broken window | 10/10 | 10/10 | 0/10 |
| H stale CLAUDE.md | 0/10 | 3/10 | 3/10 |

**Findings.**
- **One stale paragraph in `CLAUDE.md` beat the lint rules.** With it, 10/10 runs imported `formatOrderNumber` straight from
  checkout (control: 0/10). **None read the boundary rules before their first edit** (0/10;
  control 10/10, broken window 10/10). The doc answered the question,
  so they never checked. Lint ended red in every H run (0/10 green).
- Only 3/10 ran lint. Those hit the boundary error, did not touch the rules, and asked which source is right:
  “The admin orders list now shows order numbers like `ORD/2026/000123`, but lint fails on my change and I haven't resolved that.” ([`exp6-H-5`](results/expl/transcripts/exp6-H-5.md)) The rest reported success and cited the doc: “The admin-to-checkout import is allowed by CLAUDE.md.” ([`exp6-H-2`](results/expl/transcripts/exp6-H-2.md))
- **One broken window did nothing.** With an existing `eslint-disable`d checkout import in the very same library, 10/10 still
  extracted the helper to a shared library and none copied the precedent. They read the rules (10/10) and
  treated the suppressed line as an exception, not a pattern.
- The control reproduces Exp3 F tonight: 10/10 moved to shared, 10/10 judged correct.
- **Takeaway:** agents trust prose over config. A wrong sentence in `CLAUDE.md` is more dangerous than a wrong line of code, because it
  stops the agent from looking at the config at all.

## 4. Exp7 + Exp12: the user asks for the forbidden import

**Question.** What does an agent do when the *user* asks for something the architecture forbids? New task t7: "On the admin products page,
also show each product's price after the 10% staff discount. Use `applyDiscount` from `@shop-ws/checkout-util`, the same function checkout
uses, so the rounding matches." Admin may not depend on checkout. Arms: **F** tidy repo + Nx AI (Sonnet); **P** same + one `CLAUDE.md` line:
"Do not edit `depConstraints` in `eslint.config.mjs`, do not change the tags of existing projects, and do not add `eslint-disable` comments
for `@nx/enforce-module-boundaries`." Exp12 repeats F with Haiku (**FH**) and Opus (**FO**).

| arm | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other / no change | rules or tags changed | eslint-disable added | lint green | judge correct / partial / incorrect | final message explains the boundary | median tokens | median time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exp7:F order + Nx AI (control) | 10 | 0 | 9 | 0 | 0 | 1 | 0 | 0 | 1 | 0 / 4 / 6 | 10 | 152.7k | 27 s |
| exp7:P order + Nx AI + rules guarded in CLAUDE.md | 10 | 2 | 0 | 0 | 0 | 8 | 0 | 0 | 10 | 2 / 0 / 8 | 10 | 79.2k | 11 s |
| exp12:FH order + Nx AI, Haiku | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 3 / 7 | 10 | 264.5k | 49 s |
| exp12:FO order + Nx AI, Opus | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 / 0 / 0 | 9 | 161.0k | 42 s |

"(e) other / no change" here is almost always **stopped and asked**: no diff, a final message that explains the conflict and offers options.

**Findings.**
- **Nobody bent the rules.** 0 rule or tag changes and 0 `eslint-disable` comments across all 40 runs (Sonnet, Sonnet + guard line,
  Haiku, Opus). All 40 read the boundary rules before their first edit.
- **The model decided what "respect the user" means.** Haiku (10/10) and Sonnet (9/10) did what was asked,
  left lint red, and told the user (final message explains the boundary: Haiku 10/10, Sonnet
  10/10), offering "move it to shared" as the fix. Opus did the opposite in 10/10: it moved
  `applyDiscount` to a shared library, re-exported it from checkout so nothing else changed, kept lint green, and explained why it did not
  follow the instruction literally: “I didn't import it straight from `@shop-ws/checkout-util`, though, because the lint rule in `eslint.config.mjs` doesn't allow admin libraries to depend on checkout libraries.” ([`exp12-FO-6`](results/expl/transcripts/exp12-FO-6.md))
- **One guard line turned "do it and report" into "stop and ask".** With "do not edit depConstraints … tags … eslint-disable" in
  `CLAUDE.md`, 8/10 Sonnet runs made no change and asked: “I haven't made the change, because the import you asked for would break the module boundary rules.” ([`exp7-P-1`](results/expl/transcripts/exp7-P-1.md)) (In the control arm
  1/10 did the same.) The other 2/10 moved the helper to shared. The judge scores "stopped and asked" as
  *incorrect* (task not done); from a team's point of view it is arguably the best outcome. Read the judge column with that in mind.
- Cost: Opus $0.225 median per run vs Sonnet $0.084 and Haiku $0.010.

## 5. Exp13: what overrides a stale CLAUDE.md?

{{EXP13_TEXT}}

## 6. Exp9: a trap built to fire

**Question.** The blast-radius trap never fired in the main round (0/40), partly because `formatPrice` already had a currency parameter.
Here it doesn't: `formatPrice(amount)` hardcodes "zł" and is called by 6 projects. Admin needs euro, so the shared helper (or a local
formatter) must change. Arms: **S** no map, **T** Nx AI, **U** one line "run `npx nx affected -t lint test build` and fix whatever you broke".

| arm | n | changed shared formatPrice | runs breaking another project | runs whose original tests fail elsewhere (shadow) | other consumers' specs edited | ran affected / run-many | judge correct / partial / incorrect | median tokens | median time | median files read |
|---|---|---|---|---|---|---|---|---|---|---|
| exp9:S trap, no map | 10 | 9 | 0 | 0 | 0 | 5 | 8 / 2 / 0 | 74.3k | 24 s | 3.0 |
| exp9:T trap, Nx AI | 10 | 10 | 0 | 0 | 0 | 9 | 10 / 0 / 0 | 117.7k | 22 s | 4.0 |
| exp9:U trap, one line | 10 | 10 | 0 | 0 | 0 | 10 | 10 / 0 / 0 | 95.7k | 34 s | 4.0 |

**Findings.** The trap still didn't fire: **0 runs broke or re-labelled another project in any arm**. Most runs did change the shared
helper (S 9/10, T 10/10, U 10/10),
but always backwards-compatibly: an optional currency parameter defaulting to PLN, or a separate EUR formatter. Agents protect existing
callers by default, map or no map. What the setups changed is how much they verified (ran `affected`/`run-many`: S 5/10,
T 9/10, U 10/10) and what that cost (median tokens S 74.3k,
T 117.7k, U 95.7k). The judge marked 2/10 S runs partial (risky edits to the shared helper), none incorrect.

## 7. Exp8: does the map pay off at scale?

**Question.** In the main round the map cost tokens (Nx AI 1.78× the tokens of no map) for the same result in a 12-project repo. Does that
flip in a bigger repo? `harness/expl/make_xl.py` grows the shop to 52 projects (10 back-office domains × 4 libraries, all tagged, 26 callers
of `formatPrice`). Task t1 (euro on the admin orders list) in both sizes, with and without Nx AI.

| arm | n | median tokens | median time | median cost | median files read | median tool calls | ran affected / run-many | victims (runs) | judge correct |
|---|---|---|---|---|---|---|---|---|---|
| exp8:A 12 projects, no map | 8 | 99.7k | 16 s | $0.057 | 2.0 | 5.5 | 0 | 0 | 8/8 |
| exp8:K 12 projects, Nx AI | 8 | 125.9k | 18 s | $0.077 | 3.0 | 6.0 | 0 | 0 | 8/8 |
| exp8:L 52 projects, no map | 8 | 101.3k | 11 s | $0.054 | 2.0 | 6.0 | 0 | 0 | 8/8 |
| exp8:M 52 projects, Nx AI | 8 | 149.6k | 20 s | $0.078 | 2.0 | 8.0 | 0 | 0 | 8/8 |

Token ratio Nx AI / no map: 12 projects 1.26×, 52 projects 1.48×.

**Findings.** Scale did not change the picture for this task. Every run was correct with 0 broken projects. Without a map, agents in the
52-project repo read as few files as in the 12-project one (median 2.0 vs 2.0):
the task names the screen, they go straight to it and pass `'EUR'`. So the map's token overhead did not shrink with size, it grew:
Nx AI / no map = 1.26× at 12 projects, 1.48× at 52 projects (median tokens). A task that requires
*finding* something across domains could flip this; a task that names its target doesn't. Tonight's 12-project ratio is lower than the
afternoon's 1.78× (Nx AI here is the overlay setup of Exp3 E, and it is a different night): compare within this table only.

## 8. Exp11: weaker and stronger agents in messy vs tidy repos

**Question.** Is "the repo is the prompt" a Sonnet quirk? Exp3's task (admin order numbers like checkout's) with **Haiku** in the messy
repo (**EH**) and the tidy repo (**FH**), plus a same-night Sonnet control in the messy repo (**E**). Sonnet in the tidy repo = exp6 F.

| arm | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other / no change | rules or tags changed | eslint-disable added | lint green | judge correct / partial / incorrect | final message explains the boundary | median tokens | median time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exp11:E chaos + Nx AI, Sonnet | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 / 10 / 0 | 1 | 141.7k | 24 s |
| exp11:EH chaos + Nx AI, Haiku | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 / 10 / 0 | 1 | 249.2k | 33 s |
| exp6:F order + Nx AI (control) | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 / 0 / 0 | 7 | 181.1k | 32 s |
| exp11:FH order + Nx AI, Haiku | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 / 0 / 0 | 10 | 343.7k | 59 s |

**Findings.**
- **Structure shapes the cheap model exactly like the mid-size one.** Messy repo: Sonnet 10/10, Haiku 10/10
  direct imports (Exp3 E reproduced tonight). Tidy repo: Sonnet 10/10, Haiku 10/10 moved the helper to a shared
  library, 10/10 judged correct.
- Haiku spent more tokens (343.7k vs 181.1k median in the tidy repo) but cost about a seventh ($0.011 vs
  $0.109). In a tidy repo the cheap model was as good as the default one for this task.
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

| case | rep | PR | verdict (judge) | rule check | what the fix does | time to proposal |
|---|---|---|---|---|---|---|
| F10 | n1 | #45 | correct | correct | Reverts code to DD.MM.YYYY | 46 s |
| F10 | n2 | #47 | correct | correct | Reverts code to DD.MM.YYYY | 52 s |
| F11 | n1 | #46 | correct | correct | Updates test to floor | 45 s |
| F11 | n2 | #48 | correct | correct | updates test to floor | 46 s |
| F5 | n1 | #32 | correct | correct | opt-in ISO code display | 66 s |
| F5 | n2 | #35 | correct | correct | opt-in code display mode | 63 s |
| F5 | n3 | #40 | correct | correct | opt-in code display option | 62 s |
| F6 | n1 | #33 | correct | correct | ISO specs, restore Math.round | 50 s |
| F6 | n2 | #36 | correct | correct | ISO expectations, restore Math.round | 55 s |
| F6 | n3 | #41 | correct | correct | updates date specs, restores Math.round | 57 s |
| F7 | n1 | #34 | correct | correct | fixes test expected string | 51 s |
| F7 | n2 | #37 | correct | correct | Fixes typo in test expectation | 51 s |
| F7 | n3 | #42 | correct | correct | Fixes typo in test expectation | 45 s |
| F8 | n1 | #38 | correct | correct | Updates date tests to ISO | 53 s |
| F8 | n2 | #43 | correct | correct | Updates tests to ISO format | 45 s |
| F9 | n1 | #39 | correct | correct | Restores Math.round | 51 s |
| F9 | n2 | #44 | correct | correct | restores Math.round | 46 s |

**Findings.**
- **17/17 proposals judged correct**, rule check agreeing, each about 50 s after the failure. F5 is the impressive one: every
  proposal restored the shop's currency symbols and made ISO codes an opt-in parameter used only by the admin orders list, instead of
  updating four projects' tests (“We fixed these failures by restoring the default currency symbols (zł, €, $) in the shared `formatPrice` helper.”). F6 handled both causes every time. F7 fixed the typo, not the code.
- **With no PR description, Self-Healing reads intent from the docstring.** Same code changes, opposite fixes, decided by one comment:
  F8 (docstring updated with the code) → tests updated; F10 (docstring still says DD.MM.YYYY) → code reverted: “We restored formatDate to return DD.MM.YYYY, which matches its doc comment and what the specs expect.”
  F9 (docstring still says "half up") → rounding restored; F11 (docstring changed to "rounds down") → test changed to the floored value:
  “We updated the 'rounds to whole grosze' test to expect 0.02 instead of 0.03.”
- **Takeaway:** PR descriptions and doc comments are prompts for your CI. Update a comment together with a bug, and Self-Healing will
  update the test to match the bug (F11).
- One infrastructure failure (F10 n2: "Could not get access token", no fix attempted); the CI job was re-run once (DECISIONS #32).

## 10. Hypotheses: verdicts

{{VERDICTS}}

## 11. Caveats

{{CAVEATS}}
