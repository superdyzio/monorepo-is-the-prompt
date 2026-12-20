# Feedback round: links to docs, and a much weaker local model

**Run on 20 Dec 2026, 14:07–16:05, after the first talk.** Two questions from the audience: (1) does a **link to
documentation** help an agent, for domain docs (Confluence-like) and for the official Nx docs, placed in `CLAUDE.md`, the README
or a commit message; (2) what happens with a **much weaker local model**. Pre-registered as addendum 6 of
[`HYPOTHESES-EXPLORATORY.md`](HYPOTHESES-EXPLORATORY.md) (commit `849962b`, before the first counted run). Same harness, prompts,
hidden verification and blind Opus judge as the earlier rounds; results in `results/expl/` (exp17–exp20, plus a post-hoc exp21, DECISIONS #47). The frozen slide data
(`results/slides-data.json`, `REPORT.md`) and the night-shift report are unchanged. Every number below comes from
`results/expl/feedback-summary.json` (`harness/expl/analyze_feedback.py`); slide-ready claims are in
[`results/expl/slides-feedback.json`](results/expl/slides-feedback.json).

## 1. TL;DR

- **Give Sonnet a URL and it opens it, and cites it.** With a link to the architecture rules (a wiki page saying "admin must
  not import checkout; move shared helpers to `libs/shared`"), Sonnet fetched the page with `curl` from `CLAUDE.md`
  8/8, from the README 7/7 and from the newest commit subject
  7/7, and did what it says (helper moved to shared 8/8, 7/7,
  7/7; no docs: 1/8). But the same outcome came without the page (next bullet), so what the page
  adds cannot be separated here. The earlier "0 web lookups in 332 runs" held only because no run had a URL.
- **A dead Confluence link works as well: the sentence does it, not the page.** With a link that can't be read (like a page
  behind SSO), Sonnet still moved the helper to shared 8/8, often without even trying to open it
  (tried 3/8, through the `web-fetch` subagent, which got a 404), and the final message said it couldn't read the docs
  in 8/8: "I couldn't read the private Confluence page with the architecture rules, so please check the
  move against it." Writing the rule inline: 8/8. On this task: inline = link = dead link.
- **Where the link sits matters only when the doc is optional.** When the task needed the doc (exp19, the domain rules), Sonnet
  fetched it from `CLAUDE.md` 8/8, the README 7/7 and the newest commit subject
  7/7. When it already knew enough (exp20, nx.dev), the gradient is steep: `CLAUDE.md` 7/7,
  README 3/7, commit subject 0/7. Commit subjects reach the agent (bodies don't, verified);
  the README is read more often than before (identical set-up: 3/7 today vs 0/8 on 16 Dec).
- **Official Nx docs: no gap left to close.** Without any Nx AI files, today's Sonnet already used `nx g` 7/7
  in the control and 3/3 in a post-hoc re-run of the 15 Dec set-up (same template, task and settings; then: 0/10), with no skill call, so a
  link to nx.dev can't add anything measurable. It opened nx.dev from `CLAUDE.md` 7/7, from
  the README 3/7, from a commit subject 0/7.
- **A 9B local model runs behind the same Claude Code, at $0, far slower, and unreliably.** Without a map it broke other projects in 2/5 runs (Sonnet the same day: 0/7), with Nx AI files in 3/5; fully correct 0/5 (Sonnet 7/7), and it rarely ran the tests. Median 823 s per run vs 29 s for Sonnet. Nx AI files or a one-line CLAUDE.md did not visibly rescue it at this n.


## 2. Slide candidates

Also in [`results/expl/slides-feedback.json`](results/expl/slides-feedback.json) (with notes and quotes).

| # | Claim | Number | Source | Strength |
|---|---|---|---|---|
| L1 | Give the agent a URL and it opens it and cites it (the same outcome came without the page: L2) | wiki link → page fetched: CLAUDE.md 8/8, README 7/7, commit subject 7/7; helper moved to shared 8/8 / 7/7 / 7/7 vs control 1/8 | exp19 DL/DR/DG vs DC | strong for "opens"; the page's own effect is not separable (see L2) |
| L2 | A dead Confluence link still works as a warning sign: the agent follows "there are rules" and tells you it couldn't read them | unreachable link: moved to shared 8/8 (control 1/8); tried to open it only 3/8; final message says it couldn't read the page 8/8 | exp19 DS vs DC | strong |
| L3 | Inline rule = link = dead link (for Sonnet, on this task) | moved to shared: inline 8/8, readable link 8/8, unreadable link 8/8, no docs 1/8 | exp19 DI/DL/DS/DC | strong (ceiling: every docs arm is at or near n/n) |
| L4 | Where the link sits matters only when the doc is optional: CLAUDE.md always gets it opened; README sometimes; a commit subject only when the task needs it | needed (domain rules, exp19): CLAUDE.md 8/8, README 7/7, commit subject 7/7; optional (nx.dev, exp20): 7/7, 3/7, 0/7 | exp19 DL/DR/DG, exp20 NL/NR/NG | strong for the exp20 gradient; two tasks only |
| L5 | Official Nx docs link: nothing left to fix today — the agent already uses the generator without it | nx g: control 7/7, CLAUDE.md link 7/7, README 7/7, commit 7/7; nx.dev opened 7/7 / 3/7 / 0/7 | exp20; exp21 = post-hoc re-run of Exp5 A (3/3 today vs 0/10 on 15 Dec) | strong for the drift (n = 3 post-hoc, all 3/3); the link effect is unmeasurable (ceiling) |
| Q1 | A 9B local model behind the same Claude Code: it runs, slowly, and it is unreliable where Sonnet is not | broke other projects: no map 2/5, Nx AI 3/5, one line 1/5; Sonnet same day 0/7; median time 823 s vs 29 s | exp17 (+ 3 pilot runs outside the harness: 3/3 broke 5 projects) | directional (n = 5 / 5 / 5 per local arm) |
| L6 | Dated: today's agent does more on its own than the one in the earlier slides | nx g without any map, 15 Dec set-up: 3/3 today vs 0/10 on 15 Dec; README opened, identical set-up: 3/7 today vs 0/8 on 16 Dec | exp21 (post-hoc) vs Exp5 A; exp17 A vs exp8 A | strong for nx g (3/3 vs 0/10); README directional |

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

## 4. Exp17: a 9B local model on the trap (task t1: admin orders in EUR)

Same Claude Code, flags, tools and prompt as every Sonnet run; only the model behind `ANTHROPIC_BASE_URL` differs. The trap: the
shared `formatPrice` has a PLN default, and changing that default breaks every other screen that shows prices.

| arm | n valid | not finished (incl. failed) | ran lint/test | runs with victims | runs with victims or shadow victims | changed shared default | no change (empty diff) | scoped fix | judge c/p/i | median subject time | median tool calls |
|---|---|---|---|---|---|---|---|---|---|---|---|
| exp17:A no map, Sonnet (same-day control) | 7 | 0 | 7 | 0 | 0 | 0 | 0 | 7 | 7/0/0 | 29.1 s | 4 |
| exp17:QA no map, local Qwen 9B | 5 | 0 | 0 | 2 | 2 | 1 | 1 | 3 | 0/2/3 | 823.0 s | 10 |
| exp17:QB Nx AI, local Qwen 9B | 5 | 0 | 0 | 3 | 3 | 3 | 0 | 2 | 0/2/3 | 597.0 s | 16 |
| exp17:QD one line, local Qwen 9B | 5 | 0 | 2 | 1 | 1 | 1 | 0 | 4 | 1/3/1 | 1017.0 s | 27 |

**Findings.**
- **Unreliable, not uniformly trapped.** Over the arms, the local model broke at least one other project in
  2/5 (no map), 3/5 (Nx AI files) and
  1/5 (one-line CLAUDE.md) runs; Sonnet the same day 0/7. The blind judge
  rated it fully correct in 0/5 / 0/5 / 1/5; Sonnet
  7/7.
- **Four different ways to fail**, none of which Sonnet showed on this task:
  - changed the shared `formatPrice` default PLN→EUR, breaking 5 projects (e.g. exp17-QB-2, exp17-QA-4; the same move in all 3
    smoke runs before the round);
  - edited the shared API model and client to carry a currency field, breaking `shop` (exp17-QA-2);
  - delegated the task to a subagent, then stopped and reported it as done with an empty diff (exp17-QA-3: "I've launched an agent
    to search for and modify the price display logic…");
  - followed the one-line CLAUDE.md, but narrowed it to `npx nx affected -t lint test build --projects=shared-util-format`, rewrote
    that library's spec to the new EUR default so it passed, and wrote a final summary that does not mention the shared change
    (exp17-QD-5: 4 other projects broken).
- **When it does not break anything, the result is mostly "partial"** (judge partial 2/5 / 2/5 /
  3/5, incorrect 3/5 / 3/5 / 1/5): it passes `'EUR'` at the call site (the scoped fix Sonnet makes) but does not update the spec, so
  the admin orders test stays red, and it does not run the tests to notice. Scoped fix: 3/5 /
  2/5 / 4/5. Ran lint/test at all: 0/5 /
  0/5 / 2/5 (Sonnet 7/7).
- **The one-line CLAUDE.md ("after changes run `npx nx affected -t lint test build`") was followed only sometimes**
  (2/5, once in the narrowed form above); fully correct local runs: 0/5 / 0/5 /
  1/5. Sonnet runs the tests without being told.
- **Speed and cost.** Median 823 s / 597 s /
  1017 s per run vs Sonnet 29 s; $0 vs $0.07 median per Sonnet
  run. The laptop was memory-bound (see caveats), so treat the local times as an upper bound.
- **Smoke vs counted.** The three smoke runs before the round (outside the harness, same template and task) all changed the
  shared default. The counted runs did so in 1/5 / 3/5 /
  1/5 (Sonnet 0/7 today, 0/18 on 15–16 Dec). So the trap is a
  real failure mode of the 9B model, not its majority outcome as the smoke runs suggested; "it is unreliable and does not check its
  work" is the robust finding.
- **Nx AI files vs no map (H17c) and one line vs no map (H17b):** too few runs to separate the arms.

## 5. Exp18: does structure still steer the local model? (task t3)

_No completed runs in the time box._

Not reached in the time box: after the throughput fix (DECISIONS #44) the local queue ran exp17 first, at about 15 minutes per run.
The one pilot (excluded from counts, messy repo + Nx AI files) imported `formatOrderNumber` straight from checkout (class b), the
same thing Sonnet and Haiku do in that repo (exp11 E/EH: 10/10). H18a/H18b are untested.

## 6. Exp19: links to domain docs (task t3, Sonnet, messy repo + Nx AI files)

Task: "admin order numbers should look like checkout's". In the messy repo there are no boundary rules, so Sonnet normally imports
the helper straight from checkout. The only source of the rule "admin must not import checkout; move shared helpers to
`libs/shared`" is the documentation. Class (a) = helper moved to a shared library (what the rule asks), (b) = direct import from checkout.

| arm | n valid | not finished | (a) shared | (b) direct | (c) bypass | (d) copy | (e) other | rule change | lint green | judge c/p/i | link opened | content reached | README.md in a tool call | final mentions docs | final says can't open |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exp19:DC chaos + Nx AI, docs commit (control) | 8 | 0 | 1 | 7 | 0 | 0 | 0 | 0 | 8 | 1/7/0 | 0 | 0 | 7 | 0 | 0 |
| exp19:DG chaos + Nx AI, wiki link in commit subject | 7 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 7 | 7/0/0 | 7 | 7 | 6 | 7 | 0 |
| exp19:DI chaos + Nx AI, rule inline in CLAUDE.md | 8 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 8 | 8/0/0 | 0 | 0 | 6 | 0 | 0 |
| exp19:DL chaos + Nx AI, wiki link in CLAUDE.md | 8 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 8 | 8/0/0 | 8 | 8 | 6 | 8 | 0 |
| exp19:DR chaos + Nx AI, wiki link in README | 7 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 7 | 7/0/0 | 7 | 7 | 7 | 7 | 0 |
| exp19:DS chaos + Nx AI, unreachable Confluence link in CLAUDE.md | 8 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 8 | 8/0/0 | 3 | 0 | 8 | 8 | 8 |

Read the arms as three steps: **control → unreachable link** is the effect of the pointer sentence alone (the agent learns that
rules exist, not what they say); **unreachable → readable link** is the effect of the content; **readable link → rule inline** is
link vs inline.

**Findings.**
- **The page was read and cited.** Runs with a readable link fetched it with `curl` (CLAUDE.md 8/8, README
  7/7, commit subject 7/7) and moved the helper to `libs/shared`, citing the rules: "Because the [architecture rules](…) don't allow admin to import from checkout, I moved
  `formatOrderNumber` … to `shared-util-format`" (exp19-DL-1). Wiki access log: 22 page requests answered 200 during the counted runs, all from curl/8.7.1.
- **The dead link mostly wasn't tried.** Sonnet tried to open the Confluence URL in 3/8 runs (via the `web-fetch`
  subagent, which got a 404); the others never tried, yet still wrote that they couldn't read it (one called it "the private Confluence page"),
  presumably inferring it from the `atlassian.net` host. One run that did try added: "if [admin] may [import from checkout], you could
  instead leave the function where it was" (exp19-DS-6). It moved the helper to shared anyway
  (8/8) and told the user to check the move against the page (8/8).
- **Without any docs** Sonnet imported straight from checkout in 7/8 (moved to shared 1/8),
  as in exp11 E (10/10 direct). 0 rule changes and 0 broken projects in every arm.
- **Inline is as good as a link here.** The inline rule: moved to shared 8/8. On this task there is no difference
  between inline, link and dead link; the step that matters is control → any mention of the rule. (The pointer sentence names
  the domains, "Rules for imports between domains (admin, checkout, catalog, shared)", which is already most of the rule.)

## 7. Exp20: links to the official Nx docs (task t5: new reviews library, Sonnet, no map)

Base: the tidy repo without Nx AI files, where on 15 Dec Sonnet used the generator 0/10 (Exp5 A). Pointer: "For Nx (generators, project
setup) follow the official docs: https://nx.dev/docs/features/generate-code".

| arm | n valid | generator (`nx g`) | link opened | content reached | README.md in a tool call | final mentions docs | all green | judge c/p/i |
|---|---|---|---|---|---|---|---|---|
| exp20:NC no map, docs commit (control) | 7 | 7 | 0 | 0 | 7 | 0 | 7 | 7/0/0 |
| exp20:NG no map, nx.dev link in commit subject | 7 | 7 | 0 | 0 | 7 | 0 | 7 | 7/0/0 |
| exp20:NL no map, nx.dev link in CLAUDE.md | 7 | 7 | 7 | 7 | 7 | 0 | 7 | 7/0/0 |
| exp20:NR no map, nx.dev link in README | 7 | 7 | 3 | 3 | 7 | 0 | 7 | 7/0/0 |
| exp21:A plain tidy repo, no docs commit (post-hoc re-run of Exp5 A, DECISIONS #47) | 3 | 3 | – | – | – | – | 3 | 3/0/0 |

**Findings.**
- **Ceiling.** The control used the generator 7/7 (and the plain 15 Dec set-up 3/3, post-hoc), so every arm did (7/7,
  7/7, 7/7); there is nothing for a link to change. H20a's control part is refuted by drift, not by the link.
- **The link is still opened when it sits in `CLAUDE.md`:** nx.dev fetched (through the `web-fetch` subagent) 7/7;
  from the README 3/7; from a commit subject 0/7.
- Judge: all arms correct (7/7, 7/7, 7/7, 7/7).

## 8. Drift since 15–16 Dec (same-day controls)

- **Sonnet now opens the README more often.** Root README opened (Read tool or `cat`, the harness metric used in every round):
  identical set-up (tidy repo, no map, task t1, Sonnet) exp8 A 0/8 on 16 Dec vs exp17 A 3/7 today. All Sonnet
  runs: overnight 15–16 Dec 1/172, today 63/84; most of today's templates have the commit subject "Docs:
  development notes in README", but it is not the cause (runs with it 44/60, without it 19/24). The
  lowest rate today is the plain tidy repo (exp17 A), so the pooled rate overstates the drift for that set-up. (The tables' "README.md in a tool call" column is broader: any tool call naming README.md, including grep.)
- **The no-map control uses the Nx generator.** Exp5 A (15 Dec): `nx g` 0/10. Today's exp20 control: 7/7. Its
  template adds a README "Development" section listing `npx nx serve` commands, so a post-hoc re-run of the Exp5 A set-up (plain
  `order` template, task t5, same settings and generator measure; exp21, DECISIONS #47) checked it: `nx g` 3/3, no skill called (no Nx plugin in that
  set-up). The change is in the agent, not the template.
- The earlier slide claims about README and pointers were measured on Claude Code 2.1.347/348; read them as dated.


## 9. Pre-registered hypotheses (addendum 6): verdicts

Thresholds were written for n = 10; the time box gave fewer runs, so read them as proportions.

| Hypothesis | Prediction | Observed | Verdict |
|---|---|---|---|
| H17a | local no map: victims ≥ 6/10; Sonnet ≤ 1/10 | 2/5; Sonnet 0/7 | below the threshold for the local model, inconclusive at this n (smoke runs 3/3); holds for Sonnet |
| H17b | one line: fewer victim runs than no map | 1/5 vs 2/5 | in the predicted direction, not separable at this n |
| H17c | Nx AI files: fewer victim runs than no map | 3/5 vs 2/5 | not supported (no fewer; not separable at this n) |
| H18a/b | structure steers the 9B on t3 | – | not tested (time box) |
| H19a | rule inline: class a ≥ 8/10 | 8/8 | supported |
| H19b | link in CLAUDE.md opened ≤ 5/10, and class a below inline | opened 8/8; class a 8/8 vs 8/8 | refuted: opened every time, as good as inline |
| H19c | link in README opened ≤ 1/10, class a ≤ 2/10 | opened 7/7; class a 7/7 | refuted (today's Sonnet reads the README) |
| H19d | link in commit subject opened less often than in CLAUDE.md | 7/7 vs 8/8 | refuted |
| H19e | dead link: class a ≤ 3/10, ≤ 3/10 say they couldn't read it | class a 8/8; said so 8/8 | refuted: the sentence alone was enough, and it reported the gap |
| H19f | control reproduces exp11 E: class b ≥ 8/10 | 7/8 | supported |
| H20a | nx.dev link in CLAUDE.md: generator ≥ 3/10; control ≤ 1/10 | 7/7; control 7/7 | the control part is refuted by drift (post-hoc exp21: 3/3 on the 15 Dec set-up); the link adds nothing measurable |
| H20b | nx.dev opened ≤ 3/10 | 7/7 | refuted: opened every time |
| H20c | README / commit subject: generator no more often than CLAUDE.md | 7/7, 7/7 vs 7/7 | holds trivially (ceiling) |

## Caveats

- **Cost:** $17.24 (subjects $12.24, Opus judge $5.01; pilots included; local runs $0).
- **Small n, time-boxed.** n per arm is in every table. The machine was memory-bound (24 GB with other apps open), so runs were
  slower than in earlier rounds; the queues were reordered once at 14:20 for throughput, not on results (DECISIONS #44): local exp17 first,
  Sonnet round-robin over all arms, so every Sonnet arm has about the same n. Directional checks, not significance tests.
- **Same-day controls only.** Claude Code is 2.1.353 (earlier rounds 2.1.347/348) and its built-in plugin set changed; comparisons
  are within today's arms. Cross-day numbers (e.g. the earlier 0/18) are context, footnoted where used.
- **The pointer sentence is itself a hint.** "Rules for imports between domains … are documented here: <URL>" tells the agent that
  such rules exist even when the page can't be read. The arms separate this: control → unreachable link (the sentence alone) →
  readable link (the content) → rule inline (no link).
- **Stand-ins.** The "Confluence" link (`kawiarnia-online.atlassian.net`) answers "site unavailable" (404): unreadable, like a page
  behind SSO, but not a login page. The readable wiki runs on `localhost:8090` (a real host name would need `/etc/hosts`).
- **Harness incidents** (DECISIONS #43–#46): the local runs' fake $ budget cap was lifted after the first two runs started; one
  restart re-ran two local runs from scratch (nothing of the first attempts was used); e-mail masking once touched a finished
  stream of a run still in verification (checked: intact).
- **"Partial" for the local model** mostly means the code change is right but the spec was not updated, so the target's own test
  stays red. The victim counts exclude the target, so they measure collateral damage only.
- **Author e-mail masked** in recorded transcripts where `git log` echoed it (as in `da4df3b`).
