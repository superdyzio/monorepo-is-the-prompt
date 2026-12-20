"""Slide candidates of the feedback round (hand-written claims; numbers are tokens filled from feedback-summary.json).

Each entry: (id, claim, number, source, strength, notes). `t` renders tokens like {{exp19:DS.link_opened}} -> "k/n".
"""


def CLAIMS(t):
    return [
        ('L1', 'Give the agent a URL and it opens it and cites it (the same outcome came without the page: L2)',
         t('wiki link → page fetched: CLAUDE.md {{exp19:DL.content_reached}}, README {{exp19:DR.content_reached}}, '
           'commit subject {{exp19:DG.content_reached}}; helper moved to shared {{exp19:DL.class.a}} / {{exp19:DR.class.a}} / '
           '{{exp19:DG.class.a}} vs control {{exp19:DC.class.a}}'),
         'exp19 DL/DR/DG vs DC', 'strong for "opens"; the page\'s own effect is not separable (see L2)',
         'Earlier rounds: 0 web lookups in 332 runs, but no run was ever given a URL. Quote (exp19-DL-1): "Because the architecture '
         'rules (link) don\'t allow admin to import from checkout, I moved formatOrderNumber … to shared-util-format".'),
        ('L2', 'A dead Confluence link still works as a warning sign: the agent follows "there are rules" and tells you it couldn\'t read them',
         t('unreachable link: moved to shared {{exp19:DS.class.a}} (control {{exp19:DC.class.a}}); tried to open it only '
           '{{exp19:DS.link_opened}}; final message says it couldn\'t read the page {{exp19:DS.final_says_cant_open}}'),
         'exp19 DS vs DC', 'strong',
         'Quote (exp19-DS-2): "I couldn\'t read the private Confluence page with the architecture rules, so please check the move '
         'against it." The pointer sentence ("rules for imports between domains are documented here") does the work, not the page.'),
        ('L3', 'Inline rule = link = dead link (for Sonnet, on this task)',
         t('moved to shared: inline {{exp19:DI.class.a}}, readable link {{exp19:DL.class.a}}, unreadable link {{exp19:DS.class.a}}, '
           'no docs {{exp19:DC.class.a}}'),
         'exp19 DI/DL/DS/DC', 'strong (ceiling: every docs arm is at or near n/n)',
         'Cheapest effective form is one sentence in CLAUDE.md that names the rule. A link adds a fetch (curl) but no extra correctness here.'),
        ('L4', 'Where the link sits matters only when the doc is optional: CLAUDE.md always gets it opened; README sometimes; a commit subject only when the task needs it',
         t('needed (domain rules, exp19): CLAUDE.md {{exp19:DL.link_opened}}, README {{exp19:DR.link_opened}}, commit subject '
           '{{exp19:DG.link_opened}}; optional (nx.dev, exp20): {{exp20:NL.link_opened}}, {{exp20:NR.link_opened}}, {{exp20:NG.link_opened}}'),
         'exp19 DL/DR/DG, exp20 NL/NR/NG', 'strong for the exp20 gradient; two tasks only',
         'Commit subjects of the last 5 commits are injected into the prompt (stub-API probe); bodies and the README are not. '
         'A link in a commit body is invisible unless the agent runs git log/show.'),
        ('L5', 'Official Nx docs link: nothing left to fix today — the agent already uses the generator without it',
         t('nx g: control {{exp20:NC.generator}}, CLAUDE.md link {{exp20:NL.generator}}, README {{exp20:NR.generator}}, commit '
           '{{exp20:NG.generator}}; nx.dev opened {{exp20:NL.link_opened}} / {{exp20:NR.link_opened}} / {{exp20:NG.link_opened}}'),
         t('exp20; exp21 = post-hoc re-run of Exp5 A ({{exp21:A.generator}} today vs 0/10 on 15 Dec)'), t('strong for the drift (n = {{exp21:A.n}} post-hoc, all {{exp21:A.generator}}); the link effect is unmeasurable (ceiling)'),
         t('Same task and set-up on 15 Dec: generator 0/10 without a map; today {{exp21:A.generator}} with no skill call. The change is in the agent (Claude Code 2.1.353 + model), not the template.')),
        ('Q1', 'A 9B local model behind the same Claude Code: it runs, slowly, and it is unreliable where Sonnet is not',
         t('broke other projects: no map {{exp17:QA.shadow_or_victim_runs}}, Nx AI {{exp17:QB.shadow_or_victim_runs}}, one line '
           '{{exp17:QD.shadow_or_victim_runs}}; Sonnet same day {{exp17:A.shadow_or_victim_runs}}; median time '
           '{{exp17:QA.median_subject_wall_s}} s vs {{exp17:A.median_subject_wall_s}} s'),
         'exp17 (+ 3 pilot runs outside the harness: 3/3 broke 5 projects)', t('directional (n = {{exp17:QA.n}} / {{exp17:QB.n}} / {{exp17:QD.n}} per local arm)'),
         'Cost $0 vs ${{exp17:A.median_cost_usd}} median per Sonnet run (same task). Failure modes seen: changed the shared default (5 projects broken), edited the shared '
         'data model (shop broken), handed the task to a subagent and stopped with an empty diff, and (exp17-QD-5) narrowed `nx affected` '
         'to the one library it broke, rewrote its spec to the new default, and did not mention the shared change in its summary.'),
        ('L6', 'Dated: today\'s agent does more on its own than the one in the earlier slides',
         t('nx g without any map, 15 Dec set-up: {{exp21:A.generator}} today vs 0/10 on 15 Dec; README opened, identical set-up: '
           '{{README_17A}} today vs {{README_8A}} on 16 Dec'),
         'exp21 (post-hoc) vs Exp5 A; exp17 A vs exp8 A', 'strong for nx g (3/3 vs 0/10); README directional',
         'Claude Code 2.1.353 vs 2.1.347/348. Earlier slide claims that rest on "the agent does not use the generator / does not read '
         'the README" should be marked as measured on 15–16 Dec.'),
    ]
