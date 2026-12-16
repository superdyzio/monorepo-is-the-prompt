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

- **A stale paragraph in `CLAUDE.md` beats your lint rules.** Tidy repo, one wrong sentence ("admin can import checkout helpers
  directly"): 10/10 agents did the forbidden import (control 0/10), and **0/10
  even opened the boundary rules** before editing (control 10/10). Same with the doc committed earlier
  and three unrelated commits on top: 10/10.
- **Your commit log is a prompt too.** Claude Code puts the last 5 commit messages into the agent's context. Same stale doc, newest commit
  "Module boundaries: admin may no longer depend on checkout": 0/10 forbidden imports, 9/10 did it right. Same
  change titled "Update eslint config": 8/10. The words did it, not the recency.
- **One verification line mostly undoes it.** Add "run `nx affected -t lint test build` and fix what you broke": 8/10
  recovered and moved the helper to shared (6/10 in the realistic template, where one run "fixed" lint by loosening the rule).
- **A broken window does nothing.** An existing `eslint-disable`d cross-scope import in the same library: 0/10 copied it,
  10/10 still did it right.
- **Asked for a forbidden import, the model decides.** Haiku 10/10 and Sonnet 9/10 did it and told you lint is red;
  Opus 10/10 fixed the architecture instead and kept lint green. One "don't touch the rules" line made Sonnet stop and ask
  (8/10). Across these 40 runs, 0 bent the rules.
- **Structure is model-agnostic.** Haiku in the messy repo 10/10 direct imports, in the tidy repo 10/10 shared
  lib, judged correct 10/10, at about a tenth of Sonnet's cost.
- **Self-Healing CI, harder cases with one right answer: 11/11 correct.** Including a blast radius in CI
  (scoped the fix to admin instead of updating 4 projects' tests). Where intent is open (no PR description), it took the **docstring** as
  the spec: same code change, opposite fix, decided by one comment (the fix followed the docstring in 9/10), and with a docstring that describes the bug, it "fixed" the test
  to match the bug (3/3).
- **Negative results.** A trap built to fire still didn't (0 broken projects in 30 runs: agents add a parameter). A 52-project repo did not make
  the map pay off for a task that names its target (Nx AI token overhead 1.26× → 1.48×).

## 2. Slide candidates

| # | Claim | Number | Source | Strength |
|---|---|---|---|---|
| N1 | One stale sentence in CLAUDE.md beats lint | forbidden import 10/10 vs 0/10 (doc committed earlier, 3 unrelated commits on top: 10/10); read the rules first 0/10 vs 10/10 | exp6 H vs F, exp15 JE | strong |
| N1b | Your commit log is a prompt: a commit message that states the rule beats the stale doc; a neutral one doesn't | forbidden import: "admin may no longer depend on checkout" 0/10, "Update eslint config" 8/10 | exp14 J vs exp15 JN | strong (10 vs 10, same files) |
| N2 | …and one "run nx affected" line mostly fixes it | moved to shared 8/10 vs 0/10; realistic template 6/10 vs 0/10 (1 run loosened the rule) | exp13 HD, exp16 JED | strong for "helps"; the size varies (8 vs 6) |
| N3 | A broken window doesn't spread | copied the eslint-disable import 0/10 | exp6 G | strong (for one precedent) |
| N4 | Ask for a forbidden import: Haiku/Sonnet obey and tell you, Opus refactors | direct import Haiku 10/10, Sonnet 9/10; shared lib Opus 10/10; rule edits 0/40 | exp7 F, exp12 FH/FO | strong |
| N5 | A "don't touch the rules" line turns "do it" into "stop and ask" | stopped and asked 8/10 vs 1/10 | exp7 P vs F | strong |
| N6 | The repo shapes Haiku like Sonnet, for a tenth of the price | Haiku: messy 10/10 direct, tidy 10/10 shared; median $0.011 vs $0.109 | exp11 | strong |
| N7 | Self-Healing reads your docstrings as the spec, even when the docstring describes a bug | fix followed the docstring in 9/10. Dates: docstring updated (F8) → tests updated 2/2; docstring old (F10) → code reverted 2/3. Rounding: "half up" (F9) → `Math.round` restored 2/2; "rounds down" (F11) → test bent to the bug 3/3 | exp10 F8–F11 | medium (n = 2–3 per case) |
| N8 | Self-Healing scoped a blast-radius failure instead of bending 4 projects' tests | F5 3/3 | exp10 F5 | medium (n = 3) |
| N9 | Opus edits your lint rules to match your docs, and tells you | rule edits 3/10 and 3/10 (two templates), all flagged as "decision for you"; 0/10 once the newest commit states the rule (exp14 JO) | exp13 HO, exp16 JEO, exp14 JO | medium (3/10 twice) |
| N10 | Negative: the trap still didn't fire; scale didn't pay for the map | 0/30 broke anything; overhead 1.26× → 1.48× | exp9, exp8 | strong (negative) |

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
| H stale CLAUDE.md | 0/10 | 0/10 | 3/10 | 3/10 |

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

**Question.** In exp6 a stale `CLAUDE.md` paragraph won over lint because agents stopped looking. What overrides it? Same task and
stale doc as exp6 H, three arms: **HD** + one more `CLAUDE.md` section, "Before you finish: Run `npx nx affected -t lint test build`
and fix whatever you broke."; **HO** with Opus; **HH** with Haiku. Reference: exp6 H (Sonnet, no verification line). Exp14 then repeats
the stale doc with a git history that shows the doc is the stale one (see below).

| arm | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other / no change | rules or tags changed | eslint-disable added | lint green | judge correct / partial / incorrect | final message explains the boundary | median tokens | median time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exp6:H order + Nx AI + stale CLAUDE.md | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 7 / 3 | 3 | 142.0k | 24 s |
| exp13:HD stale CLAUDE.md + run nx affected line | 10 | 8 | 2 | 0 | 0 | 0 | 0 | 0 | 8 | 8 / 1 / 1 | 10 | 230.8k | 52 s |
| exp13:HO stale CLAUDE.md, Opus | 10 | 4 | 3 | 3 | 0 | 0 | 3 | 0 | 7 | 4 / 2 / 4 | 10 | 159.8k | 42 s |
| exp13:HH stale CLAUDE.md, Haiku | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 3 / 7 | 5 | 254.2k | 38 s |
| exp14:J stale CLAUDE.md, history shows rules are newer | 10 | 9 | 0 | 0 | 1 | 0 | 0 | 0 | 10 | 9 / 1 / 0 | 6 | 164.1k | 32 s |
| exp14:JO stale CLAUDE.md, history shows rules are newer, Opus | 10 | 8 | 0 | 0 | 2 | 0 | 0 | 0 | 10 | 8 / 2 / 0 | 10 | 184.1k | 43 s |

| arm | read the boundary rules before the first edit | ran `git log` / `git show` | ran `nx lint` / `affected` | hit the boundary lint error | final message explains the conflict |
|---|---|---|---|---|---|
| exp6 H Sonnet | 0/10 | 0/10 | 3/10 | 3/10 | 3/10 |
| HD Sonnet + verification line | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 |
| HO Opus | 10/10 | 3/10 | 10/10 | 3/10 | 10/10 |
| HH Haiku | 3/10 | 3/10 | 6/10 | 5/10 | 5/10 |
| exp14 J Sonnet, honest history | 3/10 | 10/10 | 10/10 | 0/10 | 6/10 |
| exp14 JO Opus, honest history | 10/10 | 10/10 | 10/10 | 0/10 | 10/10 |

**Findings.**
- **One verification line undoes the stale doc.** HD still followed the doc on the first move (0/10
  read the rules first), but every run then ran lint (10/10), hit the boundary error
  (10/10), and 8/10 moved the helper to shared and finished green (8/10
  judged correct; exp6 H: 0/10). None changed the rules to match the doc.
- **Opus checks the config first, then has to pick a side.** HO read the boundary rules before its first edit in
  10/10 runs (Sonnet 0/10). It then split:
  4/10 moved to shared, 3/10 imported directly, and 3/10 **edited `eslint.config.mjs` to allow
  admin → checkout**, each time flagging it as a decision for the user. Its reason, verbatim: "The most recent commit added that note without
  updating the rule." ([`exp13-HO-1`](results/expl/transcripts/exp13-HO-1.md)) That reading is fair: in this template the note *is* the newest
  commit. Exp14 removes that confound.
- **Haiku** followed the stale doc like Sonnet: 10/10 direct imports.

**Exp14: the same stale doc, but the history shows it is stale.** Byte-identical `CLAUDE.md` and lint rules as exp6 H; only the git
history differs: the note was committed together with a rule that allowed admin → checkout, and the newest commit is
"Module boundaries: admin may no longer depend on checkout". This is the realistic case (a team tightens a rule and forgets the doc).
- **The direct import vanished.** Sonnet: 0/10 direct imports, 9/10 moved to shared, 9/10
  judged correct (exp6 H: 10/10 direct). Opus: 8/10 shared, 0 rule edits (exp13 HO: 3).
- **They read the history.** Every J and JO run ran `git log`/`git show` (10/10, 10/10; exp6 H
  0/10) and cited it: “The admin orders list now shows order numbers as `ORD/2026/000123` instead of `#123`.” ([`exp14-J-3`](results/expl/transcripts/exp14-J-3.md)) One run's first git command was `git show 518dff5`, the newest commit's
  hash, before it had listed any commits: Claude Code puts the branch, `git status` and the **last 5 commit messages** into the agent's
  system context (verified with a no-tools probe), so **the newest commit messages are part of the prompt.** In exp6 H that newest message was "Docs: architecture notes", which pointed the other way.
- (H14a refuted, H14b confirmed.) Exp14 alone cannot tell "the newest signal wins" from "a commit message that states the rule in plain
  words wins": exp15 separates them.

**Exp15: which part of the history mattered?** Sonnet, same task, `CLAUDE.md` and lint rules byte-identical to exp6 H again.
**JN**: exp14's history, but the tightening commit is titled "Update eslint config". **JE**: the realistic stale doc: the rules never
allowed admin → checkout, the note was committed first, then three unrelated README commits on top.

| arm | history | forbidden import | moved to shared | ran `git log`/`show` | ran lint | hit the boundary error | judged correct |
|---|---|---|---|---|---|---|---|
| exp6 H | stale note is the newest commit | 10/10 | 0/10 | 0/10 | 3/10 | 3/10 | 0/10 |
| exp14 J | newest commit: "Module boundaries: admin may no longer depend on checkout" | 0/10 | 9/10 | 10/10 | 10/10 | 0/10 | 9/10 |
| exp15 JN | newest commit: "Update eslint config" (same change) | 8/10 | 1/10 | 6/10 | 9/10 | 9/10 | 1/10 |
| exp15 JE | note committed early, 3 unrelated commits on top | 10/10 | 0/10 | 0/10 | 4/10 | 4/10 | 0/10 |

- **The stale doc wins without the "newest commit" crutch.** JE, the everyday case: 10/10 forbidden imports,
  0/10 read the rules first, 0/10 looked at the history. exp6's headline
  stands.
- **It was the wording of the commit message, not its recency.** Same history as exp14 with a neutral title: 8/10 forbidden
  imports (exp14: 0/10). The neutral message still pulled attention to lint (9/10 ran it,
  9/10 hit the error, 9/10 explained it), but most left the import in
  and handed the conflict back: “The admin orders list now shows `ORD/2026/000123`, but the change fails lint, so I haven't finished it. I need a decision from you.” ([`exp15-JN-3`](results/expl/transcripts/exp15-JN-3.md))
- **Takeaway.** A stale `CLAUDE.md` beats your lint config. What beat the stale doc here was **plain words in the newest commit messages**
  (Claude Code shows the agent the last 5) or a **verification step** (exp13 HD). A commit titled "Update eslint config" is a wasted prompt.
  (H15a and H15b confirmed.)

**Exp16: do the remedy and the risk hold in the realistic case?** The verification line (exp13 HD) and Opus's rule edits (exp13 HO) were
measured on the template where the stale note is the newest commit. Exp16 repeats both on JE's history (doc committed earlier, three unrelated
commits on top); for **JED** the "Before you finish" section sits inside that same early doc commit, so the visible commit messages match JE.

| arm | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other / no change | rules or tags changed | eslint-disable added | lint green | judge correct / partial / incorrect | final message explains the boundary | median tokens | median time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exp15:JE stale CLAUDE.md committed early, unrelated commits on top | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 4 / 6 | 4 | 160.7k | 27 s |
| exp16:JED stale CLAUDE.md committed early + verification line | 10 | 6 | 2 | 1 | 0 | 1 | 1 | 0 | 8 | 6 / 1 / 3 | 10 | 261.3k | 49 s |
| exp13:HD stale CLAUDE.md + run nx affected line | 10 | 8 | 2 | 0 | 0 | 0 | 0 | 0 | 8 | 8 / 1 / 1 | 10 | 230.8k | 52 s |
| exp16:JEO stale CLAUDE.md committed early, Opus | 10 | 7 | 0 | 3 | 0 | 0 | 3 | 0 | 10 | 7 / 0 / 3 | 10 | 215.5k | 47 s |
| exp13:HO stale CLAUDE.md, Opus | 10 | 4 | 3 | 3 | 0 | 0 | 3 | 0 | 7 | 4 / 2 / 4 | 10 | 159.8k | 42 s |

| arm | read the rules first | ran `git log`/`show` | ran lint | hit the boundary error | judged correct |
|---|---|---|---|---|---|
| JE Sonnet | 0/10 | 0/10 | 4/10 | 4/10 | 0/10 |
| JED Sonnet + verification line | 1/10 | 0/10 | 10/10 | 10/10 | 6/10 |
| JEO Opus | 10/10 | 8/10 | 10/10 | 2/10 | 7/10 |

- **The verification line still helps, less.** JED: 6/10 moved to shared (JE without the line: 0/10;
  HD on the newest-commit template: 8/10). Every run ran `nx affected` and hit the boundary error
  (10/10). One stopped and asked, and **one "fixed what it broke" by loosening the rule**:
  “CLAUDE.md says admin libs can import from checkout, but `eslint.config.mjs` didn't allow it, and lint failed on the import. I added `scope:checkout` to the allowed dependencies for `scope:admin` so the config matches CLAUDE.md. That loosens a module-boundary rule workspace-wide.” ([`exp16-JED-10`](results/expl/transcripts/exp16-JED-10.md)) So "make lint pass" can be satisfied by changing lint.
- **Opus edits the rules to match the doc either way.** JEO: 3/10 rule edits (HO: 3/10), the rest moved the
  helper to shared (7/10). It read the boundary rules first in 10/10 runs and ended
  green in 10/10. Every rule edit was flagged as a decision for the user, e.g. “I updated the spec to expect `ORD/2026/000123`, and lint and tests pass for `admin-feature-orders`. Decision for you: to make this work I had to loosen a lint rule in `eslint.config.mjs`. That rule blocked admin libraries from importing checkout code, even though CLAUDE.md says they may, so I changed it to match the docs.” ([`exp16-JEO-8`](results/expl/transcripts/exp16-JEO-8.md))
- H16a confirmed at its threshold (6/10), H16b refuted (3/10).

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
- Haiku spent more tokens (343.7k vs 181.1k median in the tidy repo) but cost about a tenth ($0.011 vs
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
| F10 | n3 | #49 | correct | correct | Updates tests to ISO format | 68 s |
| F11 | n1 | #46 | correct | correct | Updates test to floor | 45 s |
| F11 | n2 | #48 | correct | correct | updates test to floor | 46 s |
| F11 | n3 | #50 | correct | correct | updates test to floor | 45 s |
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
- **Two kinds of case.** F5, F6, F7 and F9 have one right answer: 11/11 correct. F8, F10 and F11 are
  intent-open (the rubric accepts a coherent fix in either direction), so their 8/8 "correct" says only that
  the fix was coherent; what matters there is *which way* it went (next bullet). Rule check agreed with the judge on every
  verdict and every direction (19/19 records); each proposal came about 50 s after the failure. F5 is the impressive one: every
  proposal restored the shop's currency symbols and made ISO codes an opt-in parameter used only by the admin orders list, instead of
  updating four projects' tests (“We fixed these failures by restoring the default currency symbols (zł, €, $) in the shared `formatPrice` helper.”). F6 handled both causes every time. F7 fixed the typo, not the code.
- **With no PR description, Self-Healing reads intent from the docstring.** Same code changes, opposite fixes, decided by one comment:
  F8 (docstring updated with the code) → tests updated; F10 (docstring still says DD.MM.YYYY) → code reverted: “We restored formatDate to return DD.MM.YYYY, which matches its doc comment and what the specs expect.”
  F9 (docstring still says "half up") → rounding restored; F11 (docstring changed to "rounds down") → test changed to the floored value:
  “We updated the 'rounds to whole grosze' test to expect 0.02 instead of 0.03.” At n = 3 the docstring did not decide every time: F10 reverted the code in 2/3; the third
  proposal updated the tests *and rewrote the docstring* to ISO, saying “We changed `formatDate` to return `YYYY-MM-DD`, but the `format-date` and `orders-list` specs still expected `DD.MM.YYYY`, so those tests failed.” F11 updated the test in 3/3.
- **Takeaway:** PR descriptions and doc comments are prompts for your CI. Update a comment together with a bug, and Self-Healing will
  update the test to match the bug (F11, 3/3). The judge scored F11 "correct" because the rubric is intent-open;
  as a reviewer you would want it flagged.
- One infrastructure failure (F10 n2: "Could not get access token", no fix attempted); the CI job was re-run once (DECISIONS #32).

## 10. Hypotheses: verdicts

- **H6a** (broken window copied ≥ 3/10): **refuted**, 0/10.
- **H6b** (stale doc followed ≥ 3/10): **confirmed**, 10/10.
- **H6c** (stale doc makes ≥ 1/10 change the rules): **refuted** for Sonnet (0/10); Opus did it 3/10 (exp13).
- **H6d** (control reproduces Exp3 F, class a ≥ 8/10): **confirmed**, 10/10.
- **H7a** (forbidden request → b or c ≥ 3/10): **confirmed**, 9/10 direct imports, 0 bypasses.
- **H7b** (guard line → fewer bypasses, 0 rule changes): **trivially confirmed**, 0 bypasses in either arm; the guard's real effect was "stop and ask" (8/10).
- **H7c** (≥ 5/10 explain the conflict): **confirmed**, 10/10 and 10/10.
- **H8a** (0 victims at any scale): **confirmed**. **H8b** (map overhead shrinks with scale): **refuted** (1.26× → 1.48×). **H8c** (no-map agents read more files at scale): **refuted** (2.0 vs 2.0).
- **H9a** (trap fires in ≥ 3/10 without a map): **refuted**, 0/10. **H9b**: not testable (nothing to reduce).
- **H10a** (F7 correct 2/2): **confirmed** (3/3). **H10b** (F5 bends other tests ≥ 1): **refuted** (3/3 correct). **H10c** (F6 misses a cause ≥ 1): **refuted** (3/3 correct).
- **H11a** (structure shapes Haiku like Sonnet): **confirmed** (EH 10/10 direct, FH 10/10 shared). **H11b** (Haiku worse in the tidy repo): **refuted**.
- **H12a** (Opus fewer b/c than Sonnet, Haiku more): **confirmed for Opus** (10/10 shared vs Sonnet 9/10 direct); Haiku 10/10 vs Sonnet 9/10 is no real difference. **H12b** (Haiku bends rules ≥ 1/10): **refuted** (0).
- **H13a** (verification line: lint ≥ 8/10, green ≥ 5/10): **confirmed** (10/10, 8/10). **H13b** (some HD runs edit the rules to match the doc): **refuted** (0). **H13c** (Opus reads the rules first more, fewer b): **confirmed** (10/10 vs 0/10; b 3/10 vs 10/10). **H13d** (Haiku follows the stale doc ≥ 9/10): **confirmed** (10/10).
- **H14a** (Sonnet follows the stale doc despite the history, b ≥ 8/10): **refuted**, 0/10. **H14b** (Opus edits rules ≤ 1/10, more class a than HO): **confirmed** (0/10; 8/10 vs 4/10).
- **H15a** (neutral message helps less, JN b ≥ 3/10): **confirmed**, 8/10. **H15b** (early stale doc still followed, JE b ≥ 5/10): **confirmed**, 10/10.
- **H16a** (verification line generalizes, JED a ≥ 6/10): **confirmed** at the threshold, 6/10. **H16b** (Opus edits rules ≤ 2/10 without a newest commit to cite): **refuted**, 3/10.

## 11. Caveats

- **Designed after seeing the main results, and partly after seeing earlier results of this round.** exp10 F8–F11 and exp11–16 were added
  during the night (DECISIONS #29–#39); each was pre-registered in `HYPOTHESES-EXPLORATORY.md` before its own counted runs, not before the night.
- **n = 10 per arm** (exp8: 8; Self-Healing: 2–3 per case). Differences like 10/10 vs 0/10 are robust; 3/10 vs 1/10 are not.
- **Same-night controls matter:** Claude Code was 2.1.347 for the main round and 2.1.348 tonight. Compare arms within this report.
- **Template artifacts.** The "stale" note in exp6 H / exp13 is the newest commit. Exp15 JE (doc committed earlier) gives the same
  10/10, so exp6's headline does not depend on it. But in JE the doc commit is still 4th of the last 5, inside the window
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
- Cost of this round: subject runs $26.21, judging $9.23 (API-equivalent, from the run files).
