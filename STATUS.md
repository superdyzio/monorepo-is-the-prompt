# STATUS

> ## ⚠️ ACTION NEEDED (Dawid) — the experiment keeps running without these; Exp4 waits for 2–5
> 1. **Claude clean profile login:** `CLAUDE_CONFIG_DIR=~/nx-agents-claude-config claude`, log in, `/exit`. Until then runs use the fallback profile (normal login, `--setting-sources project,local`, user CLAUDE.md excluded via `claudeMdExcludes`). Final choice at the end of Phase 3 (~18:15).
> 2. ✅ Nx Cloud workspace claimed (org superdyzio, workspace monorepo-is-the-prompt) — thanks.
> 3. **Connect the GitHub VCS integration** in Nx Cloud workspace settings for `superdyzio/monorepo-is-the-prompt`. Pilot PR #1 shows `Self-Healing CI skipped — AI fixes are only available for GitHub, GitLab, and Azure DevOps repositories`, i.e. Nx Cloud doesn't see the GitHub integration yet.
> 4. **Enable AI features** (organization settings).
> 5. **Enable Self-Healing CI** (https://cloud.nx.app/go/workspace/settings/self-healing-ci), keep **GitHub PR comments ON**, **auto-apply OFF**.

- Session start: 2026-12-15 15:59 CET · DEADLINE 21:59 · runs stop-at 20:59
- Phase: 2/3 (harness + pilot)
- Done: Phase 0 (workspace, Nx Cloud id, CI w/ fix-ci + start-ci-run), Phase 1 (shop workspace, 3 baseline branches, verified trap: EUR default breaks 6 projects; boundary lint works), MCP/plugin vendored, isolation smoke tests
- Next: harness (run-all/judge/analyze/exp4), pilot runs, HYPOTHESES.md
- ETA: runs start ~18:30
- Cost so far: ~$0.2 (smoke tests) + pilot in progress
