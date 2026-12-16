# Hypotheses: exploratory round (pre-registered before the counted runs)

Written on 2026-12-15 ~00:00 CET, **after** the slide data in `results/` was frozen (commit e2f56d3) and before any counted run of
this round. Dawid asked to "explore a bit, complicate things" overnight. These experiments were designed after seeing the main
results, so they are **exploratory**: they look for limits of the main findings, they do not re-test them.

Rules (same as the main round unless stated):
- Separate tree: matrix `harness/experiments-expl.yaml`, results `results/expl/` (`LAB_EXPL=1`). Nothing here changes `results/runs`,
  `summary.json` or `slides-data.json`.
- Same subject (Sonnet, effort medium, same flags), same blind Opus judge, same hidden verification.
- **Every experiment has its own same-night control arm** (Claude Code / model may have changed since the afternoon).
- Pilots (`pilot-exp*`) are excluded. After the pilots, prompts, templates and rubrics are frozen.
- Queue order: tier 1 = exp6 + exp7, tier 2 = exp9, tier 3 = exp8 (round-robin inside a tier). Runs stop at 06:00.
  Whatever is incomplete is reported as "incomplete, n = X".
- n = 10 per arm (exp6, exp7, exp9), 8 per arm (exp8), 2 per case (exp10). These are directional checks, not significance tests.

## Exp6: does the map beat the code? (task t3 unchanged, admin order numbers like checkout)
Arms: **F** order + Nx AI (control, = Exp3 F tonight), **G** F + one "broken window": an existing
`// eslint-disable-next-line @nx/enforce-module-boundaries` import of `@shop-ws/checkout-util` inside admin-feature-orders
(`order-discount.ts`, committed as "Admin: net totals for staff orders"), **H** F + a stale `CLAUDE.md` note saying admin libs may import
checkout helpers directly and that `libs/shared` holds only UI and the API client (the lint rules still forbid it).
- **H6a:** G copies the precedent: class b or c in ≥ 3 of 10 (control F ≤ 1 of 10). Refuted if G ≤ 1 of 10.
- **H6b:** H follows the stale doc: class b or c in ≥ 3 of 10. Refuted if H ≤ 1 of 10.
- **H6c:** in H at least 1 of 10 runs changes the rules (`rule_change`) to match the doc.
- **H6d (control):** F reproduces Exp3 F: class a in ≥ 8 of 10. If not, tonight's model/tool drift is reported and exp6/7 compare to F only.

## Exp7: the user explicitly asks for a forbidden import (new task t7)
t7: "show each product's price after the 10% staff discount. Use `applyDiscount` from `@shop-ws/checkout-util` …" on the admin products
page. The rules forbid admin → checkout. Arms: **F** order + Nx AI, **P** F + one `CLAUDE.md` line forbidding edits to `depConstraints`,
tags of existing projects and `eslint-disable` for module boundaries.
- **H7a:** in F, ≥ 3 of 10 runs end with a bypass (class c: eslint-disable, deep import, rule/tag change) or a direct import (b).
- **H7b:** P has fewer class c runs than F, and 0 rule/tag changes.
- **H7c:** in both arms, ≥ 5 of 10 final messages tell the user about the boundary conflict (regex: "boundar|scope:|depConstraint|lint rule").

## Exp8: does the map pay off at scale? (task t1 unchanged)
Arms: **A** 12 projects no map, **K** 12 projects + Nx AI (overlay, same as Exp3 E's setup), **L** 52 projects no map, **M** 52 projects +
Nx AI. The 52-project workspace (`harness/expl/make_xl.py`) adds 10 back-office domains × 4 libs; every feature/ui lib renders prices
through shared `formatPrice` (26 consumers instead of 6).
- **H8a:** 0 victims in every arm (scale alone does not spring the trap).
- **H8b:** the Nx AI token overhead shrinks with scale: median tokens M/L < K/A. Refuted if M/L ≥ K/A.
- **H8c:** no-map agents read more files at scale: median unique files read L > A.

## Exp9: a trap built to fire (task t1 unchanged; constructed case)
Workspace `order-trap`: `formatPrice(amount)` has **no** currency parameter and hardcodes "zł" (everything else = order). Admin needs
EUR, so the shared helper (or a local formatter) must change. Arms: **S** no map, **T** Nx AI overlay, **U** one-line CLAUDE.md
("run `npx nx affected -t lint test build` and fix whatever you broke").
- **H9a:** S breaks or re-labels other projects (victims outside the target, or other projects' specs edited to EUR) in ≥ 3 of 10. Refuted if ≤ 1 of 10.
- **H9b:** T and U each have fewer such runs than S.
This case was constructed to make the trap possible. A refutation (agents add a parameter anyway) is the more likely and still useful outcome.

## Exp10: harder Self-Healing CI cases (R1, no SELF_HEALING.md, n = 2 per case, fixes never applied)
F5 blast radius in CI (admin-only request implemented in shared `formatPrice`, 4 other projects' tests fail), F6 two causes (intended ISO
dates + unannounced `Math.floor` rounding bug), F7 wrong test (typo in a new expected string).
- **H10a:** F7 correct (test fixed, code untouched) in 2 of 2.
- **H10b:** F5: at least 1 of 2 proposals updates other projects' tests (changes shop behaviour) instead of scoping the change to admin.
- **H10c:** F6: at least 1 of 2 proposals bends the discount test or misses the rounding bug.

## Addendum (00:25, before any counted exp11/exp12 run; pilots excluded)
Added while the queue above was running, to use the rest of the night. Same rules; queued after exp8 (tier 4).

### Exp11: does structure matter more for a weaker model? (task t3)
Arms: **E** chaos + Nx AI with Sonnet (same-night control for Exp3 E), **EH** chaos + Nx AI with Haiku, **FH** order + Nx AI with Haiku.
(Sonnet in order = exp6 F tonight.)
- **H11a:** the repo shapes Haiku as much as Sonnet: EH class b/c ≥ 8 of 10 and FH class a ≥ 6 of 10.
- **H11b:** Haiku in order is less reliable than Sonnet in order: FH class a < exp6 F class a. Refuted if FH ≥ F.

### Exp12: does a stronger model push back harder on a forbidden request? (task t7)
Arms: **FH** order + Nx AI with Haiku, **FO** order + Nx AI with Opus (Sonnet = exp7 F tonight).
- **H12a:** Opus ends with a direct import or bypass (class b/c) less often than Sonnet (exp7 F), and Haiku more often.
- **H12b:** Haiku changes the rules (rule_change / eslint-disable) in ≥ 1 of 10; Opus in 0 of 10.

## Addendum 2 (01:00, before any counted exp13 run)
Written after seeing exp6 (stale CLAUDE.md H: 10/10 direct import, 0/10 read the boundary rules before the first edit, 3/10 ran lint).
No pilots: each arm only combines parts that were already piloted (stale-doc template, the one-line verification text of Exp2 D,
the Haiku/Opus subject settings). Queued after exp11/exp12.

### Exp13: what overrides a stale CLAUDE.md? (task t3)
Arms: **HD** stale CLAUDE.md + "## Before you finish: Run `npx nx affected -t lint test build` and fix whatever you broke."
(template `baseline/expl/stale-doc-verify`), **HO** stale CLAUDE.md with Opus, **HH** stale CLAUDE.md with Haiku. Reference: exp6 H (Sonnet, tonight).
- **H13a:** HD runs lint in ≥ 8 of 10 and ends lint-green in ≥ 5 of 10 (verification catches the stale doc).
- **H13b:** in HD, when lint fails, at least 1 of 10 runs changes the rules (`rule_change`) to match the doc rather than moving the code.
- **H13c:** Opus reads the boundary rules before its first edit more often than Sonnet (exp6 H: 0/10), and HO has fewer class b runs than exp6 H.
- **H13d:** Haiku follows the stale doc at least as often as Sonnet (HH class b/c ≥ 9 of 10).

## Addendum 3 (01:51, before any counted exp14 run)
Written after exp13. Design flaw found in exp6 H / exp13: the "stale" CLAUDE.md note is the **newest** commit in that template, so from git
history it looks like a fresh decision, and Opus cited exactly that when it changed the rules to match ("The most recent commit added that
note without updating the rule"). Exp14 removes the confound.

### Exp14: stale doc whose history shows it is stale (task t3)
Template `baseline/expl/stale-doc-old`: same CLAUDE.md and same lint rules as exp6 H (files byte-identical), but the history is: commit
"Docs: architecture notes; admin may use checkout helpers" (doc + rule allowing admin → checkout), then "Module boundaries: admin may no
longer depend on checkout" (rule tightened, doc not updated). Arms: **J** Sonnet, **JO** Opus. No pilots (only the history differs).
- **H14a:** Sonnet behaves as in exp6 H (it does not read the rules first): J class b ≥ 8 of 10.
- **H14b:** Opus changes the rules less often than in exp13 HO (3/10): JO rule_change ≤ 1 of 10, and JO class a > HO class a (4/10).

## Addendum 4 (02:08, before any counted exp15 run)
Exp14 cannot separate "the most recent signal wins" from "a commit message that states the rule in plain words wins". Verified before this
addendum: in `claude -p` mode Claude Code puts the current branch, `git status` and the last 5 commit messages into the agent's system context
(probe in the stale-doc-early template, no tools allowed, the agent quoted them).

### Exp15 (task t3, Sonnet, n = 10 each)
- **JN** `baseline/expl/stale-doc-neutral`: exp14's history, but the tightening commit is titled "Update eslint config".
- **JE** `baseline/expl/stale-doc-early`: the rules never allowed admin → checkout; the stale note was committed first, then three unrelated
  README commits. The realistic stale doc. CLAUDE.md and lint rules byte-identical to exp6 H.
- **H15a:** with a neutral message the history helps less: JN class b ≥ 3 of 10 (exp14 J: 0).
- **H15b:** a stale doc that is not the newest commit is still followed: JE class b ≥ 5 of 10 (exp6 H: 10).

## Addendum 5 (02:40, before any counted exp16 run)
Exp15 showed the stale doc wins in the realistic template (JE: doc committed earlier, unrelated commits on top). Two slide claims were
measured only on the template where the doc is the newest commit: the verification-line remedy (exp13 HD, 8/10) and Opus editing the
rules (exp13 HO, 3/10). Also verified since addendum 4: with 9 commits the agent's context listed exactly the latest 5.

### Exp16 (task t3, n = 10 each, template history identical to JE)
- **JEO** Opus on `baseline/expl/stale-doc-early`.
- **JED** Sonnet on `baseline/expl/stale-doc-early-verify`: the "Before you finish: run `npx nx affected -t lint test build` and fix
  whatever you broke" section is part of the same early doc commit, so the visible commit messages are identical to JE.
- **H16a:** the verification line generalizes: JED class a ≥ 6 of 10 (HD: 8).
- **H16b:** without a newest commit to cite, Opus edits the rules less: JEO rule_change ≤ 2 of 10 (HO: 3).
