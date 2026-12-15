# STATUS

**DONE** — 2026-12-15 19:55 CET. Read `REPORT.md` and `results/slides-data.json` (with sources in `SLIDES.md`).

- Phase: 5 complete.
- Subject runs: 80/80 VALID (0 INVALID, 0 FAILED), 17:13–17:51. Exp1 A/B/C, Exp2 D, Exp3 E/F and Exp5 A/B were run at n = 10 each (primary + pre-registered extension).
- Exp4: R1 + R2 + 4b done post-deadline (see update above). Until ~21:40 it was BLOCKED: Every `nx fix-ci` step printed "Self-Healing CI skipped — AI fixes are only available for GitHub, GitLab, and Azure DevOps repositories", up to the last probe at 19:51 (`results/exp4/BLOCKED`, `readiness.json`). An earlier invalid attempt is described in DECISIONS #20 (PRs #3/#4 closed).
- Cost: $11.39 total (subjects $7.50, Opus judge $3.12, pilots/probes the rest), 12.5M tokens (1.28M non-cached). CI pipelines: 10 Exp4-related of the 14 budgeted. Nx Cloud AI credits: 0 (self-healing never ran).

**Update 23:10 — everything run.** After the GitHub VCS integration was configured, Exp4 R1 + R2 and Exp4b ran post-deadline with your OK. Self-Healing: 8/8 proposals correct (blind judge + rules agree), verified, median ~52 s. F3 changed strategy with `.nx/SELF_HEALING.md` (pinned the test TZ instead of fixing the code). Exp4b: 1 of 2 runs green on the first CI run (nothing to heal); 1 targeted `main` and got no CI. An invalid 4b attempt is archived (DECISIONS #25). During 4b the lab repo default branch was temporarily `baseline/order-nx-ai`; it is restored to `main`.

## Live demo
`demo/live-exp3.sh --prepare` the evening before, then `demo/live-exp3.sh` on stage (REPORT § 8). The Claude Code login on this machine was reported to expire 17–20 Dec: re-login before the talk.

## Open PRs in the lab repo
- #5–#7 (R1 F2–F4), #8–#11 (R2 F1–F4), #14–#15 (Exp4b): proposals only, nothing applied. Safe to close.
- #12, #13: closed (invalid 4b attempt).
- #1 and #2: Exp4 readiness probes (#2 = R1-F1) (F1 code on `baseline/order-nx-ai`), left open as evidence. Safe to close.
- #3 and #4: closed (invalid attempt, DECISIONS #20).
