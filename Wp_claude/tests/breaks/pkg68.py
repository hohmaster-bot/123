"""Break registry: package 68 (resources from sources, RULES/resources.md "Resources from sources"): places, actions, the
resources of items / feats / statuses, own counters, the rerolls as a resource row, the staff reservoir exchange."""
M, U = ("model/test_pkg68a.py",), ("ui/test_p68.py",)
CMD, CNT = "wp/commands/pool_action_cmds.py", "wp/commands/counter_cmds.py"
SRC, ACT, VIEW = "wp/model/pool_sources.py", "wp/model/pool_actions.py", "wp/model/pool_view.py"
CORE = "wp/catalog/data/class_abilities/core.json"
BOX, RB, ROWS = "wp/ui/account_block.py", "wp/ui/resources_block.py", "wp/ui/pool_rows.py"

ENTRIES = [
    # ------------------------------------------------------------ A2 / D: the actions
    dict(id="p68-over-max", file=CMD, old="    if top is not None and old + more > top:", new="    if False:", suites=M + U,
         rule="Q335: an exchange above the maximum is refused"),
    dict(id="p68-transfer-empty", file=CMD, old="    if have < need:", new="    if False:", suites=M,
         rule="an exchange of more than the giving side has is refused"),
    dict(id="p68-transfer-gives", file=CMD, old="have - need)", new="have)", suites=M + U,
         rule="part D: the mana given to the reservoir leaves the mana"),
    dict(id="p68-ratio", file=ACT, old="    return act.source, act.target, act.ratio, 1", new="    return act.source, act.target, 1, 1",
         suites=M, rule="part A2: the ratio of a transfer"),
    dict(id="p68-one-way", file=CMD, old="        if back and not act.both_ways:", new="        if False:", suites=M,
         rule="part A2: a one-way transfer does not go back"),
    dict(id="p68-spend-short", file=CMD, old="            if have < n:", new="            if False:", suites=M,
         rule="part A2: spending more than there is is refused"),
    dict(id="p68-restore-max", file=CMD, old="max(have, min(top, have + n))", new="have + n", suites=M,
         rule="part A2: a restore stops at the maximum"),
    dict(id="p68-possible", file=ACT, old="    return n if b[1] is None else min(n, max(0, b[1] - b[0]) // plus)",
         new="    return n", suites=M + U, rule="part A2: the window offers only what fits"),
    dict(id="p68-old-actions", file=VIEW, old="    return _shipped().get((pool.source, pool.pid), ())", new="    return ()",
         suites=M + U, rule="part A3: an old save gets the exchange of its class resource"),
    dict(id="p68-both-ways", file=ACT, old='"both_ways": sides_known and a.both_ways,', new='"both_ways": False,', suites=U,
         rule="part D: the window shows both ways of the exchange"),
    # ------------------------------------------------------------ A2: carriers
    dict(id="p68-status-off", file=SRC, old='(kind != "status" or is_effective(x))', new="True", suites=M,
         rule="part A2: a status brings its resource only while it is on"),
    dict(id="p68-start", file=SRC, old='if g.start == "" and', new="if", suites=M, rule="part A2: the start value of a resource"),
    dict(id="p68-race-start", file="wp/model/races.py", old="    return ch if not starts else replace(", new="    return ch if True else replace(",
         suites=M, rule="part A2: the start value of a race / class resource"),
    dict(id="p68-carrier-edit", file=SRC, old="pools.append(p if old is None or g == old else replace(p, **_shared(p.source, g)))",
         new="pools.append(p)", suites=M, rule="part A2: an edited source changes its resource"),
    dict(id="p68-from-source", file="wp/commands/pool_cmds.py", old='"pool_from_source"', new='"not_allowed"', suites=M,
         rule="D-SRC: a resource of a source is removed at the source"),
    # ------------------------------------------------------------ A4: places
    dict(id="p68-place-muse", file=CORE, old='"id": "volsh_muse_mana",', new='"id": "volsh_muse_mana_x",', suites=M,
         rule="L3: the monthly resources of the muse stand on the Class tab"),
    dict(id="p68-remind", file=VIEW, old="if p.remind or p.where == rt.REMINDER)", new="if False)", suites=M,
         rule="L3: a narrative resource is a reminder line"),
    dict(id="p68-order", file=VIEW, old="key=lambda p: p.order))", new="key=lambda p: 0))", suites=M,
         rule="part A2: the order inside a group"),
    dict(id="p68-column", file=RB, old='info[p[0]]["where"] == pt.RESOURCES)', new="True)", suites=U,
         rule="part A: only the resources of the column stand in it"),
    dict(id="p68-class-tab", file=ROWS, old='["where"] == self.where:', new='["where"] == "":', suites=U,
         rule="part A: a resource of the Class tab stands there"),
    dict(id="p68-hover", file="wp/app/pool_texts.py", old='    return tr("pool.from", name=named)', new='    return ""', suites=M + U,
         rule="part A3: the hover says where the resource is from"),
    dict(id="p68-form-start", file="wp/app/data/forms.json", old='"empty": ["max", "start"], ', new="", suites=U,
         rule="part A: the start of a resource may stay empty in the form (= full)"),
    # ------------------------------------------------------------ B: own counters
    dict(id="p68-heal-rating-topics", file="wp/app/data/topics.json",
         old='  "raise_heal_rating": [\n   "resources",\n', new='  "raise_heal_rating": [\n', suites=("app/test_topics.py",),
         rule="B: the attention of the group Uchyot is fresh after the heal rating is raised"),
    dict(id="p68-counter-negative", file=CNT, old="        if v is not None and v < 0:", new="        if False:", suites=M + U,
         rule="Q464: a counter below 0 is refused"),
    dict(id="p68-counter-name", file=CNT, old="    if not c.name:", new="    if False:", suites=M, rule="Q464: a counter has a name"),
    dict(id="p68-counter-move", file=CNT, old="ch.counters.index(c) + by", new="ch.counters.index(c)", suites=M + U,
         rule="Q464: the player orders the counters"),
    dict(id="p68-counter-text", file=BOX, old="value if most is None else num.of(value, most)", new="value", suites=U,
         rule="Q464: Name (number), with the maximum when there is one"),
    dict(id="p68-counter-over", file=BOX, old='"over_max" if tl.over_max(value, most) else ""', new='""', suites=U,
         rule="Over max: shown in the warning colour"),
    # ------------------------------------------------------------ C: rerolls
    dict(id="p68-reroll-hidden", file=BOX, old="        self.setVisible(bool(rows))", new="        self.setVisible(True)",
         suites=("ui/test_p38a.py",) + U, rule="Q461: the reroll row shows only when there are rerolls"),
    dict(id="p68-old-profile", file="wp/ui/board.py",
         old="and registry.known(i.get(\"panel\", \"\"))]",
         new="and True]",
         suites=U, rule="part C: an old layout that names the rerolls block still opens"),
]
