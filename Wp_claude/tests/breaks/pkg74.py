"""Break registry: package 74 (UI/DESIGN_SYSTEM.md 10.4 the quick panel; the HP click, Q507; RULES/resources.md the DR bypass by
the type of the damage, Q504; RULES/buffs.md the basic conditions, Q497, and the long rest, Q502)."""
A, Z, B, C = ("ui/test_p74a.py",), ("ui/test_p74d.py",), ("ui/test_p74b.py",), ("model/test_pkg74c.py",)
CW, D, E = ("ui/test_p74c.py",), ("model/test_pkg74d.py",), ("model/test_pkg74e.py",)
QC, QP, QR, RA = "wp/app/quick_cells.py", "wp/ui/quick_panel.py", "wp/ui/quick_run.py", "wp/ui/run_action.py"
DV, ST = "wp/model/defense_view.py", "wp/catalog/data/statuses/classic.json"

ENTRIES = [
    # ------------------------------------------------------------ A: the quick panel
    dict(id="p74-migrate", file=QC, old="    if saved is None:                  # the old quick buttons\n", new="    if False:\n",
         suites=A, rule="A: the old quick buttons stand in the cells on reading"),
    dict(id="p74-migrate-all", file=QC, old="        n = max(n, len(kept))\n", new="        pass\n", suites=A,
         rule="A: more old buttons than cells: the panel grows, nothing is lost"),
    dict(id="p74-key-two", file=QC, old='    return (SECOND if row else "") + KEYS[col]', new="    return KEYS[col]", suites=A,
         rule="A: the second row has the keys with Ctrl"),
    dict(id="p74-key-typing", file=QP, old="        if typing():\n            return None\n", new="", suites=A,
         rule="A: a digit typed into a field runs no cell"),
    dict(id="p74-cooldown", file=QC, old='str(have[0])), True, tr("quick.cooldown", n=cool)', new='str(have[0])), False, tr("quick.cooldown", n=cool)',
         suites=A, rule="A: a cell on cooldown is dimmed"),
    dict(id="p74-empty-zero", file=QC, old='            dim, why = True, tr("quick.none_left")', new="            pass", suites=A,
         rule="A: a consumable at 0 is dimmed"),
    dict(id="p74-empty-click", file=QP, old="if cell else self.open_chooser(i)", new="if cell else None", suites=A,
         rule="A: a click on an empty cell opens the chooser"),
    dict(id="p74-locked-edges", file=QP, old="            e.setVisible(self.editing)", new="            e.setVisible(True)", suites=Z,
         rule="A: the edges are there only in the editor mode"),
    dict(id="p74-locked-drag", file=QP, old="        if not self.editing:\n            return None\n        if self.started", new="        if self.started",
         suites=Z, rule="A: outside the editor mode a drag changes nothing"),
    dict(id="p74-locked-gear", file="wp/ui/quick_block.py", old="        self.head.setVisible(editing)", new="        self.head.setVisible(True)",
         suites=Z, rule="A: the gear is there only in the editor mode"),
    dict(id="p74-locked-settings", file="wp/ui/tab_settings.py", old="            self.w[key].setEnabled(editing)", new="            pass", suites=Z,
         rule="A: the sizes of the settings are locked outside the editor mode"),
    dict(id="p74-drag-save", file=QP, old="        return self.save(**qc.size_fields(self.session, *got))", new="        return None", suites=Z,
         rule="A: the dropped edge saves the size"),
    dict(id="p74-shrink", file=QC, old="LAYOUT: full(session)}", new="LAYOUT: full(session)[:n]}", suites=Z,
         rule="A: fewer cells hide the others, they are not lost"),
    dict(id="p74-move", file=QC, old="    out[i], out[j] = out[j], out[i]", new="    out[j] = out[i]", suites=A, rule="A: a move changes two cells"),
    dict(id="p74-status-off", file=QR, old="    st = qc.find_status(panel.session, cell[\"id\"])\n", new="    st = None\n", suites=A,
         rule="A: the second press on a status cell ends it"),
    dict(id="p74-spell", file=QR, old='    return act.cast(panel.host.win, panel.session, panel.tr, panel.host.run, cell["id"])[1]', new="    return None",
         suites=A, rule="A: a spell cell casts by the way of the Spells tab"),
    dict(id="p74-item", file=QR, old='r = act.use_item(host.run, it, host.win)', new='r = None', suites=A, rule="A: an item cell uses the item"),
    dict(id="p74-ability", file=QR, old='    return host.run("spend_charge", owner_kind=qc.FEAT, owner_id=f.fid)', new="    return None", suites=A,
         rule="A: an ability cell spends its charge"),
    dict(id="p74-refresh", file="wp/panels/data/panels.json", old='"reads": ["sheet", "items", "statuses", "resources", "combat", "defense", "skills", "attacks", "injuries", "training", "catalogs"]',
         new='"reads": []', suites=A, rule="A: the cells follow the character"),
    dict(id="p74-bottom", file="wp/ui/layout_spec.py", old="                y, h = y + h - own, own", new="                h = own", suites=("ui/test_p65b.py",),
         rule="A: the panel stands at the bottom of its column"),
    dict(id="p74-orphans", file="wp/ui/attack_list.py", old="                        w.hide()\n", new="", suites=A,
         rule="A: a row being removed is not a window of its own (it took the keys)"),
    dict(id="p74-save-retry", file="wp/storage/file_replace.py", old="    for _ in range(TRIES - 1):", new="    for _ in ():", suites=Z,
         rule="a file held for a moment does not lose the change"),
    # ------------------------------------------------------------ B: HP by a click
    dict(id="p74-hp-default", file="wp/ui/dialogs.py", old="            self.plain.setChecked(True)", new="            self.plain.setChecked(False)",
         suites=B, rule="Q507: the box is ticked by default"),
    dict(id="p74-hp-hit", file="wp/ui/resources_block.py", old="self.lose_hp(lost) if lost else self.run(command, **params)",
         new="self.run(command, **params)", suites=B, rule="Q507: not ticked = a loss is the simple hit"),
    dict(id="p74-hp-click", file="wp/ui/resources_block.py", old="self.open_editor(rid) if rid == HP else self.open_sources(rid)",
         new="self.open_sources(rid)", suites=B, rule="Q507: a click on the HP number opens the field"),
    # ------------------------------------------------------------ C: the bypass by the type
    dict(id="p74-bypass", file=DV, old='    return next((t for t in types if t in names), "")', new='    return ""', suites=C + CW,
         rule="Q504: the type named after the slash goes through the DR"),
    dict(id="p74-no-type", file=DV, old="fate = OTHER_TYPE if types else NO_TYPE", new="fate = OTHER_TYPE", suites=C,
         rule="Q504: the dry run says that a hit without a type has no DR"),
    # ------------------------------------------------------------ D: the conditions
    dict(id="p74-stat-set", file=ST, old='"id": "helpless"', new='"id": "helpless_"', suites=D, rule="Q497: the condition Helpless is there"),
    dict(id="p74-replace", file="wp/model/effect_form.py", old="not target.startswith((CONST, STAT))", new="not target.startswith(CONST)", suites=D,
         rule="Q497: an effect may set a stat score"),
    # ------------------------------------------------------------ E: the long rest
    dict(id="p74-long-short", file="wp/commands/resource_cmds.py", old="REST_ENDS = (ef.SHORT_REST, ef.LONG_REST)", new="REST_ENDS = (ef.LONG_REST,)",
         suites=E + ("model/test_pkg72a.py",), rule="Q502: the long rest ends the statuses until a short rest"),
    dict(id="p74-spell-links", file="Wp_claude/tools/build_spell_statuses.py", old=' and x["id"] in LINKED}', new="}",
         suites=("model/test_pkg57b.py",), rule="D: the spell tool does not link the new conditions by itself (Q512)"),
]
