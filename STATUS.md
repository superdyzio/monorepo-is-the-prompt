# STATUS

**Feedback round (20 Dec, 14:07–16:05; exp17–exp20): done.** Read **`REPORT-FEEDBACK.md`** (slide candidates in its § 2; the same
claims with notes and quotes in `results/expl/slides-feedback.json`, same format as `slides-expl.json`). Two audience questions after
the talk: links to docs (domain wiki / Confluence vs nx.dev; in CLAUDE.md, README or a commit subject) and a much weaker local model
(Qwen3.5-9B via LM Studio, behind the same Claude Code). Pre-registered as addendum 6 of `HYPOTHESES-EXPLORATORY.md` (commit `849962b`);
decisions #40–#47 in `DECISIONS.md`. Runs in `results/expl/` (exp17–exp20; exp21 post-hoc). Rebuild the numbers: `python3 harness/expl/analyze_feedback.py
&& python3 harness/expl/render_feedback_report.py`. Frozen slide data and the earlier reports are unchanged. Claude Code was 2.1.353
(earlier rounds 2.1.347/348); compare within today's arms. Runs: Sonnet 81 counted + 3 post-hoc (exp21, DECISIONS #47), local
Qwen 15 counted; 0 invalid. Cost $17.24 (subjects $12.24, Opus judge $5.01; pilots included; local runs $0).

**Night shift (16 Dec, ~00:00–03:00; exp6–exp16): exploratory round done.** Read **`REPORT-EXPLORATORY.md`** (slide candidates N1–N10 in its § 2).
252 exploratory agent runs (+ 12 pilots) in `results/expl/`, 0 invalid; 19 Self-Healing PRs (#32–#50; #32, #39, #45, #46 left open as props). Pre-registered in `HYPOTHESES-EXPLORATORY.md`
(five addenda, each before its counted runs). The frozen slide data (`results/slides-data.json`, `SLIDES.md`, numbers in `REPORT.md`) is unchanged
(re-ran the pipeline, byte-identical). The clickable demo has a new "Night shift" view.

**DONE** — 2026-12-15 19:55 CET. Read `REPORT.md` and `results/slides-data.json` (with sources in `SLIDES.md`).

- Phase: 5 complete.
- Subject runs: 80/80 VALID (0 INVALID, 0 FAILED), 17:13–17:51. Exp1 A/B/C, Exp2 D, Exp3 E/F and Exp5 A/B were run at n = 10 each (primary + pre-registered extension).
- Exp4: R1 + R2 + 4b done post-deadline (see update above). Until ~21:40 it was BLOCKED: Every `nx fix-ci` step printed "Self-Healing CI skipped — AI fixes are only available for GitHub, GitLab, and Azure DevOps repositories", up to the last probe at 19:51 (`results/exp4/BLOCKED`, `readiness.json`). An earlier invalid attempt is described in DECISIONS #20 (PRs #3/#4 closed).
- Cost: $11.39 total (subjects $7.50, Opus judge $3.12, pilots/probes the rest), 12.5M tokens (1.28M non-cached). CI pipelines: 10 Exp4-related of the 14 budgeted. Nx Cloud AI credits: 0 (self-healing never ran).

**Update 23:10 — everything run.** After the GitHub VCS integration was configured, Exp4 R1 + R2 and Exp4b ran post-deadline with your OK. Self-Healing (n = 3 per case and round, 24 PRs): 24/24 proposals correct (blind judge + rules agree), verified, median 50 s. F3 changed strategy with `.nx/SELF_HEALING.md`: test TZ pinned 2/3 vs 0/3 without it. Exp4b: 1 of 2 runs green on the first CI run (nothing to heal); 1 targeted `main` and got no CI. An invalid 4b attempt is archived (DECISIONS #25). During 4b the lab repo default branch was temporarily `baseline/order-nx-ai`; it is restored to `main`.

## Live demo
Clickable walkthrough: https://claude.ai/artifact/T2HtdJVJPJUNr64wSJuJQ8 (rebuild: `python3 demo/build_demo.py`, then republish `demo/clickable/index.html`).

`demo/live-exp3.sh --prepare` the evening before, then `demo/live-exp3.sh` on stage (REPORT § 8). The Claude Code login on this machine was reported to expire 17–20 Dec: re-login before the talk.

## Open PRs in the lab repo
- Open on purpose (demo props): #2 (F1), #6 + #10 (F3 without/with SELF_HEALING.md), #7 (F4); exploratory: #32 (F5 blast radius), #39 vs #46 (F9 vs F11: same `Math.floor` change, the docstring decides), #45 (F10). Everything else (#1, #3–#5, #8, #9, #11–#31, #33–#38, #40–#44, #47–#50) is closed; proposals are recorded in results/exp4/ and results/expl/exp10/.
