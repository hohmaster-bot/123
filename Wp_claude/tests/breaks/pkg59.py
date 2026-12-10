"""Break registry: package 59 (Sources and hovers, roadmap P54: the hovers of the parameters and resources, the load
items, Finesse on CMB, the record kind of every source, the base slots, the defense line, the view contract marks)."""
M = ("model/test_pkg59a.py",)
U = ("ui/test_p59.py",)
VC = ("app/test_view_contract.py",)

ENTRIES = [
    # P4 GP43: the record behind a source
    dict(id="p59-kind-race", file="wp/model/source_names.py",
         old="    if src.startswith(RACE + \":\"):\n        return RACE", new="    if src.startswith(RACE + \":\"):\n        return FEAT",
         suites=M + U, rule="a race ability is named as a race ability (Feat.source race:<id>)"),
    dict(id="p59-kind-class", file="wp/model/source_names.py",
         old="    if src.startswith(CLASS + \":\"):\n        return CLASS", new="    if src.startswith(CLASS + \":\"):\n        return FEAT",
         suites=M + U, rule="a class ability is named as a class ability (Feat.source class:<id>)"),
    dict(id="p59-kind-training", file="wp/model/source_names.py",
         old='        return ((t.name if t is not None and t.name else tid), "training")', new="        return None",
         suites=M, rule="a catalog training is named by its name, kind training"),
    dict(id="p59-kind-title", file="wp/model/source_names.py",
         old="        if src in (f.fid, f.title):", new="        if src == f.fid:",
         suites=M + U, rule="a feat effect carries the feat title as its source: found by the title too"),
    dict(id="p59-row-record", file="wp/model/sources.py",
         old="                             record=_record_kind(ch, b.source)))", new="                             record=\"\"))",
         suites=M + U, rule="every effect row of the Sources carries the record kind"),
    dict(id="p59-pain-names", file="wp/model/sources.py",
         old="    rows = [_row(\"pain:%d\" % i, PAIN_SOURCES.get(e.source, e.source) or \"source.pain_entry\", STORED, e.amount)",
         new="    rows = [_row(\"pain:%d\" % i, e.source or \"source.pain_entry\", STORED, e.amount)",
         suites=M, rule="pain entries of the engine named by i18n keys, never the English text"),
    # P3 GP42: Finesse
    dict(id="p59-finesse-cmb", file="wp/model/sources.py",
         old="    if number == \"cmb\":\n        return True", new="    if number == \"cmb\":\n        return False",
         suites=M, rule="combat.md: CMB with the Finesse feat uses Dex: the Dex row names the feat"),
    dict(id="p59-finesse-via", file="wp/model/sources.py",
         old="                row[\"via\"] = sn.finesse_feats(ch) if _by_finesse(ch, number) else ()",
         new="                row[\"via\"] = ()", suites=M, rule="the feat that chose Dex is named on the row"),
    # P5 GP31: base slots
    dict(id="p59-base-points", file="wp/model/sources_more.py",
         old='so.rule_row("base_points", points, "training.md")', new='so.rule_row("base_points", 0, "training.md")',
         suites=M, rule="training.md: every whole base point is +1 base slot (its own row)"),
    dict(id="p59-base-items", file="wp/model/sources_more.py",
         old="    items = tuple((it.name or it.iid, max(0, it.base_slot_cost), gv.TOWER_TAG in it.tags) for it in ch.items",
         new="    items = tuple((it.name or it.iid, 1, gv.TOWER_TAG in it.tags) for it in ch.items",
         suites=M, rule="gear.md: an item at the base takes its base_slot_cost"),
    dict(id="p59-base-number", file="wp/model/sources.py",
         old='          "base_slots": lambda ch: _more().base_slots(ch),                  # package 59 (GP31)\n',
         new="", suites=M + U, rule="the base slots have Sources"),
    # P1 GP28: comfort max
    dict(id="p59-comfort-bonus", file="wp/model/sources_more.py",
         old='so.stored_row("comfort_bonus", ch.comfort_bonus)', new='so.stored_row("comfort_bonus", 0)',
         suites=M, rule="resources.md: comfort max changed by class / race / items: the stored bonus is its own row"),
    dict(id="p59-comfort-click", file="wp/ui/resources_block.py",
         old='          "comfort": "comfort_max"}', new="          }",
         suites=U, rule="the comfort row opens its Sources and has a hover"),
    # P2 GP41: load
    dict(id="p59-load-dropped", file="wp/model/sources_more.py",
         old='out.append((it.name or it.iid, int(w), "dropped" if dropped else place))',
         new="out.append((it.name or it.iid, int(w), place))",
         suites=M, rule="gear.md Bag: the dropped bag does not count; the dialog says so"),
    dict(id="p59-load-detail", file="wp/model/sources.py",
         old='        out["load"] = _more().load_detail(ch)', new="        pass",
         suites=M + U, rule="the load Sources name the items that weigh"),
    # P1 the hover text
    dict(id="p59-tip-single", file="wp/app/number_tips.py",
         old='    if len(rows) == 1 and int(rows[0]["value"]) == total:', new="    if False:",
         suites=U, rule="owner: a number with a single source shows 'istochnik: <name>'"),
    dict(id="p59-tip-record", file="wp/app/number_tips.py",
         old='    return tr("tip.record", name=name, kind=tr("sources.record." + rec)) if rec else name',
         new="    return name", suites=U, rule="the hover names the kind of record (klass, rasovaya sposobnost')"),
    dict(id="p59-tip-params", file="wp/ui/screen_blocks.py",
         old='            base_tip = nt.tip(tr, self.session, nid, cell.value.text()) if self.session is not None else ""',
         new='            base_tip = ""', suites=U, rule="GP28: every parameter number has a hover"),
    dict(id="p59-tip-resources", file="wp/ui/resources_block.py",
         old="            self._tip(row, data, v)\n", new="", suites=U, rule="GP28: every resource row has a hover"),
    dict(id="p59-dialog-kind", file="wp/ui/sources_dialog.py",
         old="            self._cell(i, C_KIND, nt.record_text(tr, r))", new='            self._cell(i, C_KIND, r["kind"])',
         suites=U, rule="GP43: the kind column names the record kind in words"),
    # P6 the defense line
    dict(id="p59-defense-dr", file="wp/ui/combat_defense.py",
         old="        if d.dr:", new="        if False:", suites=U, rule="P6: damage reduction shown where it is"),
    dict(id="p59-defense-names", file="wp/ui/combat_defense.py",
         old="name=nt.record_name(session, src)", new="name=src", suites=U, rule="P6: the hover names the record"),
    # P8 Q421
    dict(id="p59-dice-large", file="wp/ui/attack_list.py",
         old='    if size == "large":', new="    if False:", suites=U,
         rule="Q421: a large character sees the medium column and the hover says so"),
    # P7 GP72
    dict(id="p59-vc-window", file="Wp_claude/tools/make_view_contract.py",
         old="        who = readers(code, pid)", new="        who = []", suites=VC,
         rule="GP72: view_contract marks the views the window reads"),
]
