"""Break registry: package 36 (P1 owner fixes; later parts add their entries below)."""
M = ("model/test_pkg36a.py",)
UI = ("ui/test_p36a.py",)
REP = ("storage/test_reports.py",)

ENTRIES = [
    dict(id="p36-report-sections", file="Wp_claude/tests/storage/test_reports.py",
         old="    if missing:\n        bad.append((os.path.basename(path), \"missing\", missing))", new="    pass",
         suites=REP, rule="owner P1.1: a report missing a fixed section fails"),
    dict(id="p36-report-short", file="Wp_claude/tests/storage/test_reports.py",
         old="    if len(lines) < MIN_LINES:", new="    if False:", suites=REP,
         rule="owner P1.1: a truncated report fails"),
    dict(id="p36-untyped", file="wp/core/bonuses.py", old='            object.__setattr__(self, "btype", UNTYPED)',
         new='            raise ValueError("unknown bonus type: %r" % (self.btype,))', suites=M + ("core/test_bonuses.py",),
         rule="decision 17: an unknown bonus type is untyped and never raises"),
    dict(id="p36-top-menus", file="wp/ui/menus.py", old="        bar.addAction(a)", new="        pass", suites=UI,
         rule="owner P1.3: Settings and Catalog are top menus"),
    dict(id="p36-court-giver", file="wp/ui/tab_logic.py",
         old='        return [(q.qid, q.name + ((" (" + courts.get(q.giver, q.giver) + ")") if q.giver else ""),',
         new="        return [(q.qid, q.name,", suites=UI, rule="owner P1.4: a court quest names its court"),
    dict(id="p36-quest-close", file="wp/ui/tab_narrative.py",
         old='            return self.run("edit_entry", collection="quests", oid=oid, done=state != "done")',
         new="            return None", suites=UI, rule="owner P1.4: a quest is closed from the Narrative tab"),
    dict(id="p36-drive-quest", file="wp/ui/tab_pages.py",
         old='            text = self.quests.get(row[0]) or tr("tabs_page.drives.no_quest")', new='            text = ""',
         suites=UI, rule="owner P1.4: the Drives tab shows the drive quest text"),
    dict(id="p36-fit-content", file="wp/ui/blocks.py",
         old="            self.setFixedSize(max(base.width(), need.width()), max(base.height(), need.height()))",
         new="            self.setFixedSize(base)", suites=UI,
         rule="owner P1.5: after a font change a block fits its content"),
    dict(id="p36-refit", file="wp/ui/window.py",
         old="        QTimer.singleShot(0, self.refit)       # the new style sheet is polished on the next event: measure again",
         new="        pass", suites=UI, rule="owner P1.5: the sizes are measured again after the new style is applied"),
]

# ---------------------------------------------------------------- P2: the engine (decisions 6-17)
M2 = ("model/test_pkg36b.py",)
UI2 = ("ui/test_p36b.py",)
ENTRIES += [
    dict(id="p36-formula-sheet", file="wp/model/formula_vars.py", old="        fn = _sheet(key)\n        if fn is not None:",
         new="        fn = None\n        if fn is not None:", suites=M2, rule="decision 12: formulas read the real sheet numbers"),
    dict(id="p36-tagged", file="wp/model/formula_vars.py",
         old='    return sum(int(it.base_slot_cost) for it in sn.at_base(ch) if tag in tuple(getattr(it, "tags", ())))',
         new="    return sum(int(it.base_slot_cost) for it in sn.at_base(ch))", suites=M2,
         rule="decision 13: tagged_base_slots counts only the items with the tag"),
    dict(id="p36-cycle", file="wp/model/formula_vars.py", old="                on_cycle.add(start)", new="                pass",
         suites=M2, rule="decision 12: a cycle in formulas is reported"),
    dict(id="p36-condition", file="wp/core/effects.py",
         old="        return not self.condition or bool((context or {}).get(COND + self.condition, False))",
         new="        return True", suites=M2 + UI2, rule="decision 7: a conditioned effect counts only while it holds"),
    dict(id="p36-situational", file="wp/core/effects.py", old="        if self.situational:\n            return False",
         new="        if False:\n            return False", suites=M2 + UI2, rule="decision 8: situational never in a total"),
    dict(id="p36-manual-cond", file="wp/model/formula_vars.py",
         old='        return cid[len(MANUAL):] in tuple(getattr(ch, "manual_conditions", ()))', new="        return False",
         suites=M2 + UI2, rule="decision 7: a manual condition is its checkbox"),
    dict(id="p36-pressure", file="wp/model/formula_vars.py",
         old='    for prefix, test in (("pressure_eq:", lambda a, b: a == b),',
         new='    for prefix, test in (("pressure_eq:", lambda a, b: a != b),', suites=M2,
         rule="owner (Reflected): +4 while the pressure is exactly 0"),
    dict(id="p36-heal-pct", file="wp/commands/resource_cmds.py",
         old='        amount = sw.percent(amount, sw.value(ch, "heal_percent"))', new="        pass", suites=M2,
         rule="decision 3: heal_percent changes the Heal button"),
    dict(id="p36-exp-pct", file="wp/commands/xp_cmds.py",
         old='        amount = sw.percent(amount, sw.value(ch, "exp_percent"))', new="        pass", suites=M2,
         rule="owner (Mordon 4): exp_percent -25"),
    dict(id="p36-pain-red", file="wp/model/body_view.py",
         old='    return max(0, pn.total_pain(ch.pain, ch.hp_current) - stg.value(ch, "pain_reduction"))',
         new="    return max(0, pn.total_pain(ch.pain, ch.hp_current))", suites=M2,
         rule="owner (puppet): pain_reduction lowers the effective pain"),
    dict(id="p36-regen-pct", file="wp/model/restores.py", old='    pct = sw.value(after, "natural_regen_percent")',
         new="    pct = 0", suites=M2, rule="owner (Ragmal): natural regeneration doubled"),
    dict(id="p36-negative-hp", file="wp/commands/combat_cmds.py", old="    new = _negative_hp(ch, new)\n",
         new="", suites=M2, rule="owner (Azana): HP below 0 gives the switch status, not dying"),
    dict(id="p36-event-fire", file="wp/commands/base.py", old="    if event:\n        state = tv.fire(state, event)",
         new="    if False:\n        state = tv.fire(state, event)", suites=M2 + UI2,
         rule="decision 6: the events fire their triggers"),
    dict(id="p36-hp-below-one", file="wp/commands/base.py", old="    if before.hp_current >= 1 > state.hp_current:",
         new="    if False:", suites=M2, rule="decision 6: HP below 1 fires hp_below_one"),
    dict(id="p36-injury-points", file="wp/commands/trigger_cmds.py",
         old="        return replace(ch, trauma=max(0, ch.trauma - int(n.amount)))", new="        return ch", suites=M2,
         rule="owner (Azana): the action lowers injury points (OT)"),
    dict(id="p36-handled", file="wp/commands/trigger_cmds.py", old="    new = _mark(_run(ch, n), nid, True)",
         new="    new = _run(ch, n)", suites=M2 + UI2, rule="decision 6: the action marks the reminder handled"),
    dict(id="p36-held-by", file="wp/model/links.py", old="    return holder_present(ch, holder)",
         new="    return True", suites=M2, rule="decision 14: a missing holder gives 'not backed'"),
    dict(id="p36-moves", file="wp/model/moves.py", old="            if mode not in best or feet >= best[mode][1]:     # a later equal one (good flight) replaces",
         new="            if mode not in best:", suites=M2, rule="decision 10: per mode the best value"),
    dict(id="p36-native", file="wp/model/race_languages.py",
         old="        out.append(Language(lid, name, native=first and not any(lg.native for lg in taken)))",
         new="        out.append(Language(lid, name, native=False))", suites=M2,
         rule="decision 16: the first race language is native"),
    dict(id="p36-typed-absorber", file="wp/core/damage.py",
         old="            if ab.dtypes and part[0] not in ab.dtypes:", new="            if False:", suites=M2,
         rule="P2.9: a typed absorber takes only its damage types"),
    dict(id="p36-star", file="wp/ui/screen_blocks.py", old="        if rows and not self.caption.text().endswith(STAR):",
         new="        if False:", suites=UI2, rule="decision 8: a star marks a cell with situational bonuses"),
]

# ---------------------------------------------------------------- P3: a race in the character (decision 15)
M3 = ("model/test_pkg36c.py",)
UI3 = ("ui/test_race36.py",)
ENTRIES += [
    dict(id="p36-race-effects", file="wp/model/races.py",   # package 40: the effects of each race ability
         old="cost=int(a.get(\"price\", 0)), effects=_effects(a), triggers", new="cost=int(a.get(\"price\", 0)), effects=(), triggers",
         suites=M3 + UI3, rule="decision 15: stat changes and HP are effects of the race"),
    dict(id="p36-race-auto", file="wp/catalog/data/packs/ranniag.json",   # package 40: the race packs decide it
         old='"race_abilities:rahim_speed",', new='"race_abilities:rahim_speed", "race_abilities:dragon_flight",',
         suites=("model/test_pkg40c.py",), rule="decision 9: a priced race ability is bought, not given"),
    dict(id="p36-race-source", file="wp/model/races.py", old="def source_of(rid):\n    return SOURCE + rid",
         new="def source_of(rid):\n    return \"\"", suites=M3, rule="decision 15: race copies carry the source race:<id>"),
    dict(id="p36-race-needs", file="wp/commands/catalog_take_cmds.py",   # package 40: the catalog Buy checks it
         old="    if check and need and not any(f.fid == need for f in ch.feats):", new="    if False:", suites=M3,
         rule="decision 9: a chain: the second ability needs the first"),
    dict(id="p36-race-price", file="wp/commands/catalog_take_cmds.py",   # package 40: the catalog Buy pays it
         old="        left = tr.pay(ch.training, int(cost), tr.TRAINING)", new="        left = ch.training",
         suites=M3 + UI3, rule="decision 9: a race trait is paid in training"),
]

# ---------------------------------------------------------------- P4: the owner's 12 races (data)
M4 = ("model/test_races36.py",)
ENTRIES += [
    dict(id="p36-azana-static", file="wp/catalog/data/race_abilities/ranniag.json", old='"absorber:pool:static"',
         new='"absorber:pool:none"', suites=M4, rule="owner (Azana): the static pool takes the electric damage"),
    dict(id="p36-azana-confused", file="wp/catalog/data/race_abilities/ranniag.json", old='"status:confused"',
         new='"dying"', suites=M4, rule="owner (Azana): below 0 HP confused, not dying"),
    dict(id="p36-reflected-zero", file="wp/catalog/data/race_abilities/ranniag.json", old='"in_combat&pressure_eq:0"',
         new='"in_combat"', suites=M4, rule="owner (Reflected): +4 only while the pressure is 0"),
    dict(id="p36-skerde-hp", file="wp/catalog/data/race_abilities/ranniag.json", old='"min(base_slots, 4 * level)"',
         new='"base_slots"', suites=M4, rule="owner (Skerde): HP = base slots, at most 4 x level"),
    dict(id="p36-skerde-cha", file="wp/catalog/data/race_abilities/ranniag.json", old='"tagged_base_slots:trophy / 4"',
         new='"tagged_base_slots:trophy / 2"', suites=M4, rule="owner (Skerde): +1 Cha per four trophy slots"),
    dict(id="p36-ragmal-str", file="wp/catalog/data/race_abilities/ranniag.json", old='"mana_max / 10"',
         new='"mana_max / 5"', suites=M4, rule="owner (Ragmal): +1 Str per 10 maximum mana"),
    dict(id="p36-ulstanger-heal", file="wp/catalog/data/race_abilities/godbound.json", old='"heal_percent"',
         new='"heal_percent_x"', suites=M4, rule="owner (Ulstanger): half healing from positive energy"),
    dict(id="p36-mordon-choice", file="wp/catalog/data/race_abilities/ranniag.json", old='"manual:Mordon +2 Str"',
         new='"manual:Mordon +2 Dex"', suites=M4, rule="owner (Mordon): +2 to the chosen characteristic"),
]
