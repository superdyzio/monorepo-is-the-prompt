# Feedback round: links to docs, and a much weaker local model

**Run on 20 Dec 2026, 14:07–16:05, after the first talk.** Two questions from the audience: (1) does a **link to
documentation** help an agent, for domain docs (Confluence-like) and for the official Nx docs, placed in `CLAUDE.md`, the README
or a commit message; (2) what happens with a **much weaker local model**. Pre-registered as addendum 6 of
[`HYPOTHESES-EXPLORATORY.md`](HYPOTHESES-EXPLORATORY.md) (commit `849962b`, before the first counted run). Same harness, prompts,
hidden verification and blind Opus judge as the earlier rounds; results in `results/expl/` (exp17–exp20). The frozen slide data
(`results/slides-data.json`, `REPORT.md`) and the night-shift report are unchanged. Every number below comes from
`results/expl/feedback-summary.json` (`harness/expl/analyze_feedback.py`); slide-ready claims are in
[`results/expl/slides-feedback.json`](results/expl/slides-feedback.json).

<!-- TLDR -->

<!-- CANDIDATES -->

## 3. Checked before any run (free, deterministic)

- **Only commit subjects reach the agent.** Claude Code puts the subject lines of the last 5 commits into the agent's context;
  commit **bodies are not there, and neither is the README**. Verified by pointing Claude Code at a local stub API and reading the
  request it sends. A link in a commit body is invisible by construction; a link in the README is seen only if the agent opens the README.
- **Agents don't look things up on their own.** Retro count over the 332 recorded runs of the earlier rounds
  ([`results/retro-doc-pointers.md`](results/retro-doc-pointers.md)): `nx_docs` 0/266, `PLUGIN.md` 0/266, web lookups 0/332
  (the `web-fetch` subagent: 0 as well). The Nx AI `CLAUDE.md` line "invoke the nx-workspace skill first": Sonnet 0/186, Opus 0/40,
  Haiku 6/40. The exception: the nx-generate skill on the scaffolding task, 10/10. No earlier run had ever been given a URL.
- **How an agent can open a link.** The subject has no WebFetch tool of its own; it can `curl` the URL or delegate to the
  `web-fetch` subagent (which has WebFetch). Behind a non-Anthropic endpoint (the local model) WebSearch is not offered at all.
- **The local model runs behind the same Claude Code.** LM Studio 0.4.9 serves an Anthropic-compatible API, so the harness only
  changes `ANTHROPIC_BASE_URL`: same Claude Code 2.1.353, flags, tools, skills, MCP and prompt. Model: Qwen3.5-9B (GGUF, 128k
  context). Cost $0; wall times are not comparable with Sonnet (local hardware, see caveats).

<!-- RESULTS -->

## Caveats

- **Small n, time-boxed.** n per arm is in every table. The machine was memory-bound (24 GB with other apps open), so runs were
  slower than in earlier rounds; the queue was reprioritised once before any result was seen (DECISIONS #44): local exp17 first,
  Sonnet round-robin over all arms. Directional checks, not significance tests.
- **Same-day controls only.** Claude Code is 2.1.353 (earlier rounds 2.1.347/348) and its built-in plugin set changed; comparisons
  are within today's arms. Cross-day numbers (e.g. the earlier 0/18) are context, footnoted where used.
- **The pointer sentence is itself a hint.** "Rules for imports between domains … are documented here: <URL>" tells the agent that
  such rules exist even when the page can't be read. The arms separate this: control → unreachable link (the sentence alone) →
  readable link (the content) → rule inline (no link).
- **Stand-ins.** The "Confluence" link (`kawiarnia-online.atlassian.net`) answers "site unavailable" (404): unreadable, like a page
  behind SSO, but not a login page. The readable wiki runs on `localhost:8090` (a real host name would need `/etc/hosts`).
- **Harness incidents** (DECISIONS #43–#45): the local runs' fake $ budget cap was lifted after the first two runs started; one
  restart re-ran two local runs from scratch (nothing of the first attempts was used).
- **Author e-mail masked** in recorded transcripts where `git log` echoed it (as in `da4df3b`).
