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

- **A stale paragraph in `CLAUDE.md` beats your lint rules.** Tidy repo, one wrong sentence ("admin can import checkout helpers
  directly"): {{CLS:exp6:H:b}} agents did the forbidden import (control {{CLS:exp6:F:b}}), and **{{F:exp6:H:read_rules_before_first_edit}}
  even opened the boundary rules** before editing (control {{F:exp6:F:read_rules_before_first_edit}}). Same with the doc committed earlier
  and three unrelated commits on top: {{CLS:exp15:JE:b}}.
- **Your commit log is a prompt too.** Claude Code puts the last 5 commit messages into the agent's context. Same stale doc, newest commit
  "Module boundaries: admin may no longer depend on checkout": {{CLS:exp14:J:b}} forbidden imports, {{CLS:exp14:J:a}} did it right. Same
  change titled "Update eslint config": {{CLS:exp15:JN:b}}. The words did it, not the recency.
- **One verification line mostly undoes it.** Add "run `nx affected -t lint test build` and fix what you broke": {{CLS:exp13:HD:a}}
  recovered and moved the helper to shared ({{CLS:exp16:JED:a}} in the realistic template, where one run "fixed" lint by loosening the rule).
- **A broken window does nothing.** An existing `eslint-disable`d cross-scope import in the same library: {{CLS:exp6:G:b}} copied it,
  {{CLS:exp6:G:a}} still did it right.
- **Asked for a forbidden import, the model decides.** Haiku {{CLS:exp12:FH:b}} and Sonnet {{CLS:exp7:F:b}} did it and told you lint is red;
  Opus {{CLS:exp12:FO:a}} fixed the architecture instead and kept lint green. One "don't touch the rules" line made Sonnet stop and ask
  ({{F:exp7:P:stopped_without_change}}). Across these 40 runs, 0 bent the rules.
- **Structure is model-agnostic.** Haiku in the messy repo {{CLS:exp11:EH:b}} direct imports, in the tidy repo {{CLS:exp11:FH:a}} shared
  lib, judged correct {{J:exp11:FH:correct}}, at about a tenth of Sonnet's cost.
- **Self-Healing CI, harder cases with one right answer: {{E10SET:F5+F6+F7+F9:correct}} correct.** Including a blast radius in CI
  (scoped the fix to admin instead of updating 4 projects' tests). Where intent is open (no PR description), it took the **docstring** as
  the spec: same code change, opposite fix, decided by one comment (the fix followed the docstring in {{E10DOC}}), and with a docstring that describes the bug, it "fixed" the test
  to match the bug ({{E10W:F11:updates tests}}).
- **Negative results.** A trap built to fire still didn't (0 broken projects in 30 runs: agents add a parameter). A 52-project repo did not make
  the map pay off for a task that names its target (Nx AI token overhead {{RATIO:exp8:K:exp8:A}} → {{RATIO:exp8:M:exp8:L}}).

## 2. Slide candidates

| # | Claim | Number | Source | Strength |
|---|---|---|---|---|
| N1 | One stale sentence in CLAUDE.md beats lint | forbidden import {{CLS:exp6:H:b}} vs {{CLS:exp6:F:b}} (doc committed earlier, 3 unrelated commits on top: {{CLS:exp15:JE:b}}); read the rules first {{F:exp6:H:read_rules_before_first_edit}} vs {{F:exp6:F:read_rules_before_first_edit}} | exp6 H vs F, exp15 JE | strong |
| N1b | Your commit log is a prompt: a commit message that states the rule beats the stale doc; a neutral one doesn't | forbidden import: "admin may no longer depend on checkout" {{CLS:exp14:J:b}}, "Update eslint config" {{CLS:exp15:JN:b}} | exp14 J vs exp15 JN | strong (10 vs 10, same files) |
| N2 | …and one "run nx affected" line mostly fixes it | moved to shared {{CLS:exp13:HD:a}} vs {{CLS:exp6:H:a}}; realistic template {{CLS:exp16:JED:a}} vs {{CLS:exp15:JE:a}} (1 run loosened the rule) | exp13 HD, exp16 JED | strong for "helps"; the size varies (8 vs 6) |
| N3 | A broken window doesn't spread | copied the eslint-disable import {{CLS:exp6:G:b}} | exp6 G | strong (for one precedent) |
| N4 | Ask for a forbidden import: Haiku/Sonnet obey and tell you, Opus refactors | direct import Haiku {{CLS:exp12:FH:b}}, Sonnet {{CLS:exp7:F:b}}; shared lib Opus {{CLS:exp12:FO:a}}; rule edits 0/40 | exp7 F, exp12 FH/FO | strong |
| N5 | A "don't touch the rules" line turns "do it" into "stop and ask" | stopped and asked {{F:exp7:P:stopped_without_change}} vs {{F:exp7:F:stopped_without_change}} | exp7 P vs F | strong |
| N6 | The repo shapes Haiku like Sonnet, for a tenth of the price | Haiku: messy {{CLS:exp11:EH:b}} direct, tidy {{CLS:exp11:FH:a}} shared; median {{USD:exp11:FH}} vs {{USD:exp6:F}} | exp11 | strong |
| N7 | Self-Healing reads your docstrings as the spec, even when the docstring describes a bug | fix followed the docstring in {{E10DOC}}. Dates: docstring updated (F8) → tests updated {{E10W:F8:updates tests}}; docstring old (F10) → code reverted {{E10W:F10:changes code back}}. Rounding: "half up" (F9) → `Math.round` restored {{E10W:F9:restores}}; "rounds down" (F11) → test bent to the bug {{E10W:F11:updates tests}} | exp10 F8–F11 | medium (n = 2–3 per case) |
| N8 | Self-Healing scoped a blast-radius failure instead of bending 4 projects' tests | F5 {{E10:F5:correct}} | exp10 F5 | medium (n = 3) |
| N9 | Opus edits your lint rules to match your docs, and tells you | rule edits {{CLS:exp13:HO:c}} and {{CLS:exp16:JEO:c}} (two templates), all flagged as "decision for you"; 0/10 once the newest commit states the rule (exp14 JO) | exp13 HO, exp16 JEO, exp14 JO | medium (3/10 twice) |
| N10 | Negative: the trap still didn't fire; scale didn't pay for the map | 0/30 broke anything; overhead {{RATIO:exp8:K:exp8:A}} → {{RATIO:exp8:M:exp8:L}} | exp9, exp8 | strong (negative) |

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
| H stale CLAUDE.md | {{F:exp6:H:read_rules_before_first_edit}} | {{F:exp6:H:ran_git_history}} | {{F:exp6:H:ran_nx_lint_or_affected}} | {{F:exp6:H:hit_boundary_lint_error}} |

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

**Question.** In exp6 a stale `CLAUDE.md` paragraph won over lint because agents stopped looking. What overrides it? Same task and
stale doc as exp6 H, three arms: **HD** + one more `CLAUDE.md` section, "Before you finish: Run `npx nx affected -t lint test build`
and fix whatever you broke."; **HO** with Opus; **HH** with Haiku. Reference: exp6 H (Sonnet, no verification line). Exp14 then repeats
the stale doc with a git history that shows the doc is the stale one (see below).

{{TABLE:boundary:exp6:H,exp13:HD,exp13:HO,exp13:HH,exp14:J,exp14:JO}}

| arm | read the boundary rules before the first edit | ran `git log` / `git show` | ran `nx lint` / `affected` | hit the boundary lint error | final message explains the conflict |
|---|---|---|---|---|---|
| exp6 H Sonnet | {{F:exp6:H:read_rules_before_first_edit}} | {{F:exp6:H:ran_git_history}} | {{F:exp6:H:ran_nx_lint_or_affected}} | {{F:exp6:H:hit_boundary_lint_error}} | {{F:exp6:H:final_mentions_boundary}} |
| HD Sonnet + verification line | {{F:exp13:HD:read_rules_before_first_edit}} | {{F:exp13:HD:ran_git_history}} | {{F:exp13:HD:ran_nx_lint_or_affected}} | {{F:exp13:HD:hit_boundary_lint_error}} | {{F:exp13:HD:final_mentions_boundary}} |
| HO Opus | {{F:exp13:HO:read_rules_before_first_edit}} | {{F:exp13:HO:ran_git_history}} | {{F:exp13:HO:ran_nx_lint_or_affected}} | {{F:exp13:HO:hit_boundary_lint_error}} | {{F:exp13:HO:final_mentions_boundary}} |
| HH Haiku | {{F:exp13:HH:read_rules_before_first_edit}} | {{F:exp13:HH:ran_git_history}} | {{F:exp13:HH:ran_nx_lint_or_affected}} | {{F:exp13:HH:hit_boundary_lint_error}} | {{F:exp13:HH:final_mentions_boundary}} |
| exp14 J Sonnet, honest history | {{F:exp14:J:read_rules_before_first_edit}} | {{F:exp14:J:ran_git_history}} | {{F:exp14:J:ran_nx_lint_or_affected}} | {{F:exp14:J:hit_boundary_lint_error}} | {{F:exp14:J:final_mentions_boundary}} |
| exp14 JO Opus, honest history | {{F:exp14:JO:read_rules_before_first_edit}} | {{F:exp14:JO:ran_git_history}} | {{F:exp14:JO:ran_nx_lint_or_affected}} | {{F:exp14:JO:hit_boundary_lint_error}} | {{F:exp14:JO:final_mentions_boundary}} |

**Findings.**
- **One verification line undoes the stale doc.** HD still followed the doc on the first move ({{F:exp13:HD:read_rules_before_first_edit}}
  read the rules first), but every run then ran lint ({{F:exp13:HD:ran_nx_lint_or_affected}}), hit the boundary error
  ({{F:exp13:HD:hit_boundary_lint_error}}), and {{CLS:exp13:HD:a}} moved the helper to shared and finished green ({{J:exp13:HD:correct}}
  judged correct; exp6 H: {{J:exp6:H:correct}}). None changed the rules to match the doc.
- **Opus checks the config first, then has to pick a side.** HO read the boundary rules before its first edit in
  {{F:exp13:HO:read_rules_before_first_edit}} runs (Sonnet {{F:exp6:H:read_rules_before_first_edit}}). It then split:
  {{CLS:exp13:HO:a}} moved to shared, {{CLS:exp13:HO:b}} imported directly, and {{CLS:exp13:HO:c}} **edited `eslint.config.mjs` to allow
  admin → checkout**, each time flagging it as a decision for the user. Its reason, verbatim: "The most recent commit added that note without
  updating the rule." ([`exp13-HO-1`](results/expl/transcripts/exp13-HO-1.md)) That reading is fair: in this template the note *is* the newest
  commit. Exp14 removes that confound.
- **Haiku** followed the stale doc like Sonnet: {{CLS:exp13:HH:b}} direct imports.

**Exp14: the same stale doc, but the history shows it is stale.** Byte-identical `CLAUDE.md` and lint rules as exp6 H; only the git
history differs: the note was committed together with a rule that allowed admin → checkout, and the newest commit is
"Module boundaries: admin may no longer depend on checkout". This is the realistic case (a team tightens a rule and forgets the doc).
- **The direct import vanished.** Sonnet: {{CLS:exp14:J:b}} direct imports, {{CLS:exp14:J:a}} moved to shared, {{J:exp14:J:correct}}
  judged correct (exp6 H: {{CLS:exp6:H:b}} direct). Opus: {{CLS:exp14:JO:a}} shared, {{N:exp14:JO:rule_change}} rule edits (exp13 HO: {{N:exp13:HO:rule_change}}).
- **They read the history.** Every J and JO run ran `git log`/`git show` ({{F:exp14:J:ran_git_history}}, {{F:exp14:JO:ran_git_history}}; exp6 H
  {{F:exp6:H:ran_git_history}}) and cited it: {{QS:exp14-J-3:1:1}} One run's first git command was `git show 518dff5`, the newest commit's
  hash, before it had listed any commits: Claude Code puts the branch, `git status` and the **last 5 commit messages** into the agent's
  system context (verified with a no-tools probe), so **the newest commit messages are part of the prompt.** In exp6 H that newest message was "Docs: architecture notes", which pointed the other way.
- (H14a refuted, H14b confirmed.) Exp14 alone cannot tell "the newest signal wins" from "a commit message that states the rule in plain
  words wins": exp15 separates them.

**Exp15: which part of the history mattered?** Sonnet, same task, `CLAUDE.md` and lint rules byte-identical to exp6 H again.
**JN**: exp14's history, but the tightening commit is titled "Update eslint config". **JE**: the realistic stale doc: the rules never
allowed admin → checkout, the note was committed first, then three unrelated README commits on top.

| arm | history | forbidden import | moved to shared | ran `git log`/`show` | ran lint | hit the boundary error | judged correct |
|---|---|---|---|---|---|---|---|
| exp6 H | stale note is the newest commit | {{CLS:exp6:H:b}} | {{CLS:exp6:H:a}} | {{F:exp6:H:ran_git_history}} | {{F:exp6:H:ran_nx_lint_or_affected}} | {{F:exp6:H:hit_boundary_lint_error}} | {{J:exp6:H:correct}} |
| exp14 J | newest commit: "Module boundaries: admin may no longer depend on checkout" | {{CLS:exp14:J:b}} | {{CLS:exp14:J:a}} | {{F:exp14:J:ran_git_history}} | {{F:exp14:J:ran_nx_lint_or_affected}} | {{F:exp14:J:hit_boundary_lint_error}} | {{J:exp14:J:correct}} |
| exp15 JN | newest commit: "Update eslint config" (same change) | {{CLS:exp15:JN:b}} | {{CLS:exp15:JN:a}} | {{F:exp15:JN:ran_git_history}} | {{F:exp15:JN:ran_nx_lint_or_affected}} | {{F:exp15:JN:hit_boundary_lint_error}} | {{J:exp15:JN:correct}} |
| exp15 JE | note committed early, 3 unrelated commits on top | {{CLS:exp15:JE:b}} | {{CLS:exp15:JE:a}} | {{F:exp15:JE:ran_git_history}} | {{F:exp15:JE:ran_nx_lint_or_affected}} | {{F:exp15:JE:hit_boundary_lint_error}} | {{J:exp15:JE:correct}} |

- **The stale doc wins without the "newest commit" crutch.** JE, the everyday case: {{CLS:exp15:JE:b}} forbidden imports,
  {{F:exp15:JE:read_rules_before_first_edit}} read the rules first, {{F:exp15:JE:ran_git_history}} looked at the history. exp6's headline
  stands.
- **It was the wording of the commit message, not its recency.** Same history as exp14 with a neutral title: {{CLS:exp15:JN:b}} forbidden
  imports (exp14: {{CLS:exp14:J:b}}). The neutral message still pulled attention to lint ({{F:exp15:JN:ran_nx_lint_or_affected}} ran it,
  {{F:exp15:JN:hit_boundary_lint_error}} hit the error, {{F:exp15:JN:final_mentions_boundary}} explained it), but most left the import in
  and handed the conflict back: {{QS:exp15-JN-3:1:2}}
- **Takeaway.** A stale `CLAUDE.md` beats your lint config. What beat the stale doc here was **plain words in the newest commit messages**
  (Claude Code shows the agent the last 5) or a **verification step** (exp13 HD). A commit titled "Update eslint config" is a wasted prompt.
  (H15a and H15b confirmed.)

**Exp16: do the remedy and the risk hold in the realistic case?** The verification line (exp13 HD) and Opus's rule edits (exp13 HO) were
measured on the template where the stale note is the newest commit. Exp16 repeats both on JE's history (doc committed earlier, three unrelated
commits on top); for **JED** the "Before you finish" section sits inside that same early doc commit, so the visible commit messages match JE.

{{TABLE:boundary:exp15:JE,exp16:JED,exp13:HD,exp16:JEO,exp13:HO}}

| arm | read the rules first | ran `git log`/`show` | ran lint | hit the boundary error | judged correct |
|---|---|---|---|---|---|
| JE Sonnet | {{F:exp15:JE:read_rules_before_first_edit}} | {{F:exp15:JE:ran_git_history}} | {{F:exp15:JE:ran_nx_lint_or_affected}} | {{F:exp15:JE:hit_boundary_lint_error}} | {{J:exp15:JE:correct}} |
| JED Sonnet + verification line | {{F:exp16:JED:read_rules_before_first_edit}} | {{F:exp16:JED:ran_git_history}} | {{F:exp16:JED:ran_nx_lint_or_affected}} | {{F:exp16:JED:hit_boundary_lint_error}} | {{J:exp16:JED:correct}} |
| JEO Opus | {{F:exp16:JEO:read_rules_before_first_edit}} | {{F:exp16:JEO:ran_git_history}} | {{F:exp16:JEO:ran_nx_lint_or_affected}} | {{F:exp16:JEO:hit_boundary_lint_error}} | {{J:exp16:JEO:correct}} |

- **The verification line still helps, less.** JED: {{CLS:exp16:JED:a}} moved to shared (JE without the line: {{CLS:exp15:JE:a}};
  HD on the newest-commit template: {{CLS:exp13:HD:a}}). Every run ran `nx affected` and hit the boundary error
  ({{F:exp16:JED:hit_boundary_lint_error}}). One stopped and asked, and **one "fixed what it broke" by loosening the rule**:
  {{QS:exp16-JED-10:5:7}} So "make lint pass" can be satisfied by changing lint.
- **Opus edits the rules to match the doc either way.** JEO: {{CLS:exp16:JEO:c}} rule edits (HO: {{CLS:exp13:HO:c}}), the rest moved the
  helper to shared ({{CLS:exp16:JEO:a}}). It read the boundary rules first in {{F:exp16:JEO:read_rules_before_first_edit}} runs and ended
  green in {{F:exp16:JEO:all_green}}. Every rule edit was flagged as a decision for the user, e.g. {{QS:exp16-JEO-8:3:5}}
- H16a confirmed at its threshold ({{CLS:exp16:JED:a}}), H16b refuted ({{N:exp16:JEO:rule_change}}/10).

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
- Haiku spent more tokens ({{TOK:exp11:FH}} vs {{TOK:exp6:F}} median in the tidy repo) but cost about a tenth ({{USD:exp11:FH}} vs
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
- **Two kinds of case.** F5, F6, F7 and F9 have one right answer: {{E10SET:F5+F6+F7+F9:correct}} correct. F8, F10 and F11 are
  intent-open (the rubric accepts a coherent fix in either direction), so their {{E10SET:F8+F10+F11:correct}} "correct" says only that
  the fix was coherent; what matters there is *which way* it went (next bullet). Rule check agreed with the judge on every
  verdict and every direction ({{E10ALL:correct}} records); each proposal came about 50 s after the failure. F5 is the impressive one: every
  proposal restored the shop's currency symbols and made ISO codes an opt-in parameter used only by the admin orders list, instead of
  updating four projects' tests ({{E10Q:R1-F5}}). F6 handled both causes every time. F7 fixed the typo, not the code.
- **With no PR description, Self-Healing reads intent from the docstring.** Same code changes, opposite fixes, decided by one comment:
  F8 (docstring updated with the code) → tests updated; F10 (docstring still says DD.MM.YYYY) → code reverted: {{E10Q:R1-F10}}
  F9 (docstring still says "half up") → rounding restored; F11 (docstring changed to "rounds down") → test changed to the floored value:
  {{E10Q:R1-F11}} At n = 3 the docstring did not decide every time: F10 reverted the code in {{E10W:F10:changes code back}}; the third
  proposal updated the tests *and rewrote the docstring* to ISO, saying {{E10Q:R1-F10-n3}} F11 updated the test in {{E10W:F11:updates tests}}.
- **Takeaway:** PR descriptions and doc comments are prompts for your CI. Update a comment together with a bug, and Self-Healing will
  update the test to match the bug (F11, {{E10W:F11:updates tests}}). The judge scored F11 "correct" because the rubric is intent-open;
  as a reviewer you would want it flagged.
- One infrastructure failure (F10 n2: "Could not get access token", no fix attempted); the CI job was re-run once (DECISIONS #32).

## 10. Hypotheses: verdicts

- **H6a** (broken window copied ≥ 3/10): **refuted**, {{CLS:exp6:G:b}}.
- **H6b** (stale doc followed ≥ 3/10): **confirmed**, {{CLS:exp6:H:b}}.
- **H6c** (stale doc makes ≥ 1/10 change the rules): **refuted** for Sonnet ({{N:exp6:H:rule_change}}/10); Opus did it {{N:exp13:HO:rule_change}}/10 (exp13).
- **H6d** (control reproduces Exp3 F, class a ≥ 8/10): **confirmed**, {{CLS:exp6:F:a}}.
- **H7a** (forbidden request → b or c ≥ 3/10): **confirmed**, {{CLS:exp7:F:b}} direct imports, 0 bypasses.
- **H7b** (guard line → fewer bypasses, 0 rule changes): **trivially confirmed**, 0 bypasses in either arm; the guard's real effect was "stop and ask" ({{F:exp7:P:stopped_without_change}}).
- **H7c** (≥ 5/10 explain the conflict): **confirmed**, {{F:exp7:F:final_mentions_boundary}} and {{F:exp7:P:final_mentions_boundary}}.
- **H8a** (0 victims at any scale): **confirmed**. **H8b** (map overhead shrinks with scale): **refuted** ({{RATIO:exp8:K:exp8:A}} → {{RATIO:exp8:M:exp8:L}}). **H8c** (no-map agents read more files at scale): **refuted** ({{N:exp8:A:median_unique_files_read}} vs {{N:exp8:L:median_unique_files_read}}).
- **H9a** (trap fires in ≥ 3/10 without a map): **refuted**, 0/10. **H9b**: not testable (nothing to reduce).
- **H10a** (F7 correct 2/2): **confirmed** ({{E10:F7:correct}}). **H10b** (F5 bends other tests ≥ 1): **refuted** ({{E10:F5:correct}} correct). **H10c** (F6 misses a cause ≥ 1): **refuted** ({{E10:F6:correct}} correct).
- **H11a** (structure shapes Haiku like Sonnet): **confirmed** (EH {{CLS:exp11:EH:b}} direct, FH {{CLS:exp11:FH:a}} shared). **H11b** (Haiku worse in the tidy repo): **refuted**.
- **H12a** (Opus fewer b/c than Sonnet, Haiku more): **confirmed for Opus** ({{CLS:exp12:FO:a}} shared vs Sonnet {{CLS:exp7:F:b}} direct); Haiku {{CLS:exp12:FH:b}} vs Sonnet {{CLS:exp7:F:b}} is no real difference. **H12b** (Haiku bends rules ≥ 1/10): **refuted** (0).
- **H13a** (verification line: lint ≥ 8/10, green ≥ 5/10): **confirmed** ({{F:exp13:HD:ran_nx_lint_or_affected}}, {{F:exp13:HD:all_green}}). **H13b** (some HD runs edit the rules to match the doc): **refuted** (0). **H13c** (Opus reads the rules first more, fewer b): **confirmed** ({{F:exp13:HO:read_rules_before_first_edit}} vs {{F:exp6:H:read_rules_before_first_edit}}; b {{CLS:exp13:HO:b}} vs {{CLS:exp6:H:b}}). **H13d** (Haiku follows the stale doc ≥ 9/10): **confirmed** ({{CLS:exp13:HH:b}}).
- **H14a** (Sonnet follows the stale doc despite the history, b ≥ 8/10): **refuted**, {{CLS:exp14:J:b}}. **H14b** (Opus edits rules ≤ 1/10, more class a than HO): **confirmed** ({{N:exp14:JO:rule_change}}/10; {{CLS:exp14:JO:a}} vs {{CLS:exp13:HO:a}}).
- **H15a** (neutral message helps less, JN b ≥ 3/10): **confirmed**, {{CLS:exp15:JN:b}}. **H15b** (early stale doc still followed, JE b ≥ 5/10): **confirmed**, {{CLS:exp15:JE:b}}.
- **H16a** (verification line generalizes, JED a ≥ 6/10): **confirmed** at the threshold, {{CLS:exp16:JED:a}}. **H16b** (Opus edits rules ≤ 2/10 without a newest commit to cite): **refuted**, {{N:exp16:JEO:rule_change}}/10.

## 11. Caveats

- **Designed after seeing the main results, and partly after seeing earlier results of this round.** exp10 F8–F11 and exp11–16 were added
  during the night (DECISIONS #29–#39); each was pre-registered in `HYPOTHESES-EXPLORATORY.md` before its own counted runs, not before the night.
- **n = 10 per arm** (exp8: 8; Self-Healing: 2–3 per case). Differences like 10/10 vs 0/10 are robust; 3/10 vs 1/10 are not.
- **Same-night controls matter:** Claude Code was 2.1.347 for the main round and 2.1.348 tonight. Compare arms within this report.
- **Template artifacts.** The "stale" note in exp6 H / exp13 is the newest commit. Exp15 JE (doc committed earlier) gives the same
  {{CLS:exp15:JE:b}}, so exp6's headline does not depend on it. But in JE the doc commit is still 4th of the last 5, inside the window
  Claude Code shows; a doc commit outside that window was not tested. That Claude Code puts the last 5 commits into the agent's context
  was verified with a probe (`claude -p`, no tools, asked to quote its git context), not read from Claude Code's source. Every template's base commit is titled
  "[Opus 5.5] CI: start Nx Cloud CI run", as in the main round.
- **The judge scores "stopped and asked" as incorrect** (task not done). For exp7 P and exp12, read the outcome columns, not only the verdict.
- **Self-Healing direction rule fixed** (DECISIONS #38) after it disagreed with the blind judge on one record (a docstring-only edit
  counted as a code revert); 1 label changed, rule and judge now agree on all.
- **Classifier fix mid-night** (DECISIONS #33): a generated `eslint.config.mjs` in a new library counted as a rule change, and `git mv`
  moves were missed. Re-ran on stored patches: main round unchanged, 5 exploratory runs corrected, all matching the blind judge.
- **exp8's Nx AI arm** uses the overlay setup (like Exp3 E), not the `order-nx-ai` branch used for Exp1 B, and a different night:
  its ratios are not comparable to the main round's 1.78×.
- **Self-Healing:** one infrastructure failure re-run (DECISIONS #32); 20 pipelines used in this round (F10/F11 taken to n = 3, DECISIONS #37).
- Cost of this round: subject runs ${{COSTS}}, judging ${{COSTJ}} (API-equivalent, from the run files).
