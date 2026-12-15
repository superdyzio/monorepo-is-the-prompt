# STATUS

> ## ⚠️ ACTION NEEDED (Dawid) — the experiment keeps running without these; Exp4 waits for 2–5
> 1. **Claude clean profile login:** `CLAUDE_CONFIG_DIR=~/nx-agents-claude-config claude`, log in, `/exit`. Until then runs use the fallback profile (normal login, `--setting-sources project,local`, user CLAUDE.md excluded via `claudeMdExcludes`). Final choice at the end of Phase 3 (~18:15).
> 2. ✅ Nx Cloud workspace claimed (org superdyzio, workspace monorepo-is-the-prompt) — thanks.
> 3. **⚠️ STILL BLOCKING EXP4 — Connect the GitHub VCS integration** in Nx Cloud workspace settings for `superdyzio/monorepo-is-the-prompt`. Pilot PR #1 shows `Self-Healing CI skipped — AI fixes are only available for GitHub, GitLab, and Azure DevOps repositories`, i.e. Nx Cloud doesn't see the GitHub integration yet.
> 4. **Enable AI features** (organization settings).
> 5. **Enable Self-Healing CI** (https://cloud.nx.app/go/workspace/settings/self-healing-ci), keep **GitHub PR comments ON**, **auto-apply OFF**.

- Session start: 2026-12-15 15:59 CET · DEADLINE 21:59 · runs stop-at 20:59
- Phase: 4→5 — subject queue DONE (80/80 VALID, 17:51); Exp4 waiting for Nx Cloud VCS integration (probe PR #2); Phase 5 analysis in progress
- Done: Phase 0 (workspace, Nx Cloud id, CI w/ fix-ci + start-ci-run), Phase 1 (shop workspace, 3 baseline branches, verified trap: EUR default breaks 6 projects; boundary lint works), MCP/plugin vendored, isolation smoke tests
- Done (Phase 2/3): harness (run-one, run-all, wait, judge, analyze, exp4), pilot 8/8 VALID, victim self-test PASS, HYPOTHESES.md committed, profile = fallback (clean profile not logged in)
- Next: runs in background; Exp4 waits for Nx Cloud VCS integration (readiness re-check every 30 min, BLOCKED at 19:59)
- ETA: primary queue ~25 min, extension ~40 min; Phase 5 analysis after
- Cost so far: subjects $7.50 + judge $3.12 (+ pilot/smoke ~$1.5) · 11.4M tokens (1.28M non-cached) · CI pipelines: 5 Exp4-related of 14
