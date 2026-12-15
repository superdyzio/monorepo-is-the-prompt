# STATUS

**DONE** — 2026-12-15 19:55 CET. Read `REPORT.md` and `results/slides-data.json` (with sources in `SLIDES.md`).

- Phase: 5 complete.
- Subject runs: 80/80 VALID (0 INVALID, 0 FAILED), 17:13–17:51. Exp1 A/B/C, Exp2 D, Exp3 E/F and Exp5 A/B were run at n = 10 each (primary + pre-registered extension).
- Exp4: R1 done post-deadline (4/4 correct); R2 and Exp4b not run. Until ~21:40 it was BLOCKED: Every `nx fix-ci` step printed "Self-Healing CI skipped — AI fixes are only available for GitHub, GitLab, and Azure DevOps repositories", up to the last probe at 19:51 (`results/exp4/BLOCKED`, `readiness.json`). An earlier invalid attempt is described in DECISIONS #20 (PRs #3/#4 closed).
- Cost: $11.39 total (subjects $7.50, Opus judge $3.12, pilots/probes the rest), 12.5M tokens (1.28M non-cached). CI pipelines: 10 Exp4-related of the 14 budgeted. Nx Cloud AI credits: 0 (self-healing never ran).

**Update 22:35:** after the GitHub VCS integration was configured (~21:40), Exp4 **R1 ran post-deadline with your OK**: PRs #2, #5, #6, #7. 4/4 proposals were verified and correct (REPORT § Exp4). R2 (`.nx/SELF_HEALING.md`) and 4b were not run. To run R2: raise `MAX_CI_PIPELINES` (15 of 17 used, R2 needs 4) and run `python3 harness/exp4.py --stop-at HH:MM` (R1 results are kept).

## If you want Exp4 later (optional, after the talk or before it)
1. In Nx Cloud, workspace `monorepo-is-the-prompt`: connect the **GitHub VCS integration** for `superdyzio/monorepo-is-the-prompt`.
2. Enable **AI features** (organization settings).
3. Enable **Self-Healing CI**, with GitHub PR comments ON and auto-apply OFF.
4. In `harness/config.sh`, raise `MAX_CI_PIPELINES` (10 of 14 are used; R1 + R2 need ~7 more) and move `DEADLINE` to the new day; otherwise exp4.py blocks immediately.
5. Rerun the probe (`gh run rerun 49596125721`). Once its fix-ci step stops saying "skipped", run `rm results/exp4/BLOCKED && python3 harness/exp4.py --stop-at HH:MM`, then `python3 harness/exp4_classify.py`, then `cd harness && python3 analyze.py && python3 extra.py && python3 slides.py && python3 report.py`. The probe PR #2 is reused as R1-F1.

## Live demo
`demo/live-exp3.sh --prepare` the evening before, then `demo/live-exp3.sh` on stage (REPORT § 8). The Claude Code login on this machine was reported to expire 17–20 Dec: re-login before the talk.

## Open PRs in the lab repo
- #5, #6, #7: Exp4 R1 cases F2–F4 (proposals only, nothing applied). Safe to close.
- #1 and #2: Exp4 readiness probes (#2 = R1-F1) (F1 code on `baseline/order-nx-ai`), left open as evidence. Safe to close.
- #3 and #4: closed (invalid attempt, DECISIONS #20).
