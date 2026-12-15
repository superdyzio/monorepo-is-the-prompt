# STATUS

> ## ⚠️ ACTION NEEDED (Dawid) — the experiment keeps running without these; Exp4 waits for 1–5
> 1. **Claude clean profile login:** in a terminal run `CLAUDE_CONFIG_DIR=~/nx-agents-claude-config claude`, log in, then `/exit`. (Until then pilot runs use the fallback profile; the final choice is made at the end of Phase 3.)
> 2. **Claim the Nx Cloud workspace:** open https://cloud.nx.app/connect/1XXovXpll9 (workspace `nxCloudId` 6b2156996b69a4ee42cd248f) and claim it into your org.
> 3. **Connect the GitHub VCS integration** for `superdyzio/monorepo-is-the-prompt` (workspace settings → VCS integration).
> 4. **Enable AI features** (organization settings → AI features).
> 5. **Enable Self-Healing CI** (https://cloud.nx.app/go/workspace/settings/self-healing-ci); keep **GitHub PR comments ON**.
> 6. **Turn auto-apply OFF** ("Auto-apply verified code changes": no include patterns / disabled).

- Session start: 2026-12-15 15:59 CET
- DEADLINE: 2026-12-15 21:59 CET (runs stop-at 20:59)
- Phase: 0 (bootstrap)
- Done: tool check, Nx 24.1.1 workspace on main, Nx Cloud connect (nxCloudId in nx.json), CI workflow with `nx fix-ci`
- Next: Nx workspace, Nx Cloud connect, CI
- ETA: —
- Cost so far: $0
