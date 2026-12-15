# DECISIONS

Log of non-trivial decisions (what / why / alternative).

| # | Time | Decision | Why | Alternative |
|---|---|---|---|---|
| 1 | 15:59 | The pasted experiment prompt is treated as Dawid's explicit authorisation to push to `main`, open PRs and spend on headless `claude -p` runs in this repo. | Global CLAUDE.md asks to come to him before pushing to main / spending; the prompt explicitly orders both and says nobody will answer. | Stop and ask (would stall the whole run). |
| 2 | 15:59 | Commit subjects use `[Opus 5.5] …` and no Co-Authored-By trailer. | Dawid's global git preferences. | — |
| 3 | 16:00 | `timeout` is not installed on macOS; harness uses a small python `timeout` (kills the whole process group, exit 124) at `RUNS_DIR/_bin/timeout`, vendored into `harness/bin/timeout`. | No coreutils; installing brew packages = new dependency outside the repo. | `brew install coreutils`. |
| 4 | 16:00 | `RUNS_DIR=~/monorepo-is-the-prompt-runs` kept: no `CLAUDE.md`/`CLAUDE.local.md` in `~`, `/Users` or `/`. | Rule in §5. | `/tmp`. |
| 5 | 16:00 | Clean profile `~/nx-agents-claude-config` created with `autoMemoryEnabled:false` (+ env `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`). It is not logged in → ACTION NEEDED. | §5 / Phase 0.6. | — |
