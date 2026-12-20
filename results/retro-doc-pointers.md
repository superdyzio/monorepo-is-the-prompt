# Retro count: did agents follow the doc pointers?

No new runs. Counted over the recorded transcripts by `harness/retro_doc_pointers.py`.

| Pointer | Runs that followed it |
|---|---|
| nx_docs (MCP docs tool) | 0 of 266 |
| PLUGIN.md / node_modules docs read | 0 of 266 |
| web lookup (WebSearch, curl; WebFetch not available) | 0 of 332 |
| nx ... --help | 7 of 266 |
| nx --help, scaffolding task | 6 of 10 |
| nx-generate skill, scaffolding task | 10 of 10 |
| nx-generate skill, other tasks | 1 of 256 |
| nx-workspace skill ("invoke first") | 6 of 266 |
| nx-workspace skill, Haiku | 6 of 40 |
| nx-workspace skill, Sonnet | 0 of 186 |
| nx-workspace skill, Opus | 0 of 40 |

Runs: 332 (with the Nx AI CLAUDE.md: 266).
Caveat: WebFetch was not in the agents' tool list, and no CLAUDE.md or commit message in the experiments held a URL, so this says nothing yet about an explicit link; that needs its own run.
