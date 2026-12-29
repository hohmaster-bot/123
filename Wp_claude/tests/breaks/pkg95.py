"""Package 95: the breaks of the message of several lines, and of what the package adds after it."""
T = ("ui/test_p95_things.py",)
Z = ("ui/test_p95_rest.py",)
P = ("model/test_p95_mind.py",)
H = ("ui/test_p95_hero.py",)
N = ("ui/test_p95_creation.py",)
K = ("ui/test_p95_catalog.py",)
R = ("ui/test_p95_training.py",)
M, X = ("ui/test_p95_call.py",), ("ui/test_p95_beasts.py",)
L, C = ("ui/test_p95_lines.py",), ("ui/test_p95_cast.py",)
ENTRIES = [
    dict(id="p95-one", file="wp/roll20/page.py", old="    if text.startswith(ONE):\n", new="    if False:\n", suites=L, rule="[OWNER 28 Dec 23:38] ONE message of several lines"),
    dict(id="p95-crit", file="wp/app/roll_lines.py", old='return "" if reading else "*%s*" % fields[0]', new='return "*%s*" % fields[0]', suites=L,
         rule="[OWNER 23:41] the crit in words only while the reading is off"),
    dict(id="p95-half", file="wp/app/roll_lines.py", old='    if row.get("halved"): ', new="    if False: ", suites=L, rule="half of a damage is rounded once: one box"),
    dict(id="p95-dc", file="wp/app/roll_lines.py", old="if words is not None and dc is not None else []", new="if dc is not None else []", suites=L,
         rule="[OWNER 23:42] the DC only of a spell with a save"),
    dict(id="p95-one-price", file="wp/commands/cast_more.py", old='ch = REGISTRY["creature_add_status"](ch, cid=cid, status=st, ticks=ticks).state', new="pass", suites=C,
         rule="N3: a cast on a creature puts the status on it"),
    dict(id="p95-self", file="wp/ui/run_action.py", old="mine = who is None or sreach.HERO in who", new="mine = True", suites=C, rule="N3: To another = nothing on the hero"),
    dict(id="p95-personal", file="wp/app/spell_reach.py", old=" and not spell_blocks.own_only(spell)", new="", suites=C, rule="N3: a personal spell has no small button"),
    dict(id="p95-distance", file="wp/app/spell_distance.py", old='int(m["more"]) * (int(level) // int(m["per"] or 1))', new='int(m["more"]) * int(level) // int(m["per"] or 1)', suites=C,
         rule="95.2: +5 ft for every WHOLE 2 levels"),
    dict(id="p95-tabs", file="wp/ui/data/layout_spec.json", old='"tab_columns": 4', new='"tab_columns": 8', suites=C, rule="N1: two rows of four"),
    dict(id="p95-calls", file="wp/app/creature_view.py", old='for by in e.get("called_by") or () if by.get("spell") == eid)', new='for by in e.get("called_by") or ())', suites=M,
         rule="6: a spell calls ONLY its creatures"),
    dict(id="p95-bound", file="wp/app/creature_view.py", old='if called or not e.get("called_by")]', new="]", suites=M, rule="6: the list of a bound animal does not show them"),
    dict(id="p95-chosen", file="wp/ui/ns_beasts.py", old="now = self.chosen.get(key) if self.chosen.get(key) in ids else key", new="now = key", suites=X,
         rule="4: the numbers are those of the chosen one"),
    dict(id="p95-class-circle", file="wp/app/catalog_spells.py", old="            n = levels(r.entry).get(cls)\n", new="            n = circles(r.entry)[0]\n", suites=K,
         rule="[OWNER 28 Dec 22:27] the circle belongs to the class"),
    dict(id="p95-search", file="wp/app/catalog_spells.py", old="sorted((m for m in made if m[0]), key=lambda x: x[:-1])", new="(m for m in made if m[0])", suites=K,
         rule="C4: the whole name first, then its beginning"),
    dict(id="p95-refused", file="wp/ui/ns_catalog_card.py", old="        main.setEnabled(why is None)\n", new="", suites=K, rule="C2: refused = the main button is grey"),
    dict(id="p95-whom", file="wp/ui/ns_catalog_card.py", old='cid = self.whom if cv.card(page.session, self.whom) is not None else ""', new='cid = ""', suites=K, rule="C11: a status for the chosen creature"),
    dict(id="p95-main-thing", file="wp/ui/ns_things.py", old='return next((k for k in MAIN_KEYS if k in fit), "")', new='return ""', suites=T, rule="95.3: ONE main button by the kind of the thing"),
    dict(id="p95-doll-all", file="wp/ui/ns_things.py", old='("legs", ("belt", "belt_pouch", "legs", "feet")),', new='("legs", ("belt",)),', suites=T, rule="95.3: the places from head to foot in their parts"),
    dict(id="p95-no-row", file="wp/app/training_lines.py", old="if one is not None and (every or one.refusal is None or one.kind == LIST):", new="if one is not None:", suites=R,
         rule="95.6 [OWNER]: no such option = no row"),
    dict(id="p95-short", file="wp/app/training_lines.py", old="if isinstance(price, int) and price > have else", new="if False else", suites=R,
         rule="95.6 [OWNER]: too little training = grey with 'there is 300, it takes 600'"),
    dict(id="p95-ask", file="wp/ui/ns_confirm.py", old="            return self.turn(True)\n", new="            pass\n", suites=R, rule="95.6 [OWNER]: the end of a cycle asks once"),
    dict(id="p95-race-facts", file="wp/app/creation_facts.py", old='found["stat:" + a])) for a in ABILITIES if found', new='0)) for a in ABILITIES if found', suites=N,
         rule="95.7 [OWNER]: the main numbers of a race stand in its row"),
    dict(id="p95-was", file="wp/ui/creation_window.py", old="            self.base = numbers(self.session)\n", new="            self.base = {}\n", suites=N, rule="95.7: was -> is"),
    dict(id="p95-bright", file="wp/ui/creation_window.py", old='cp.PRIMARY if last else ""', new="cp.PRIMARY", suites=N, rule="95.7: only 'next' is bright, 'Create' on the last step"),
    dict(id="p95-one-place", file="wp/ui/ns_hero.py", old=" and not of_race(found[r[0]]) and not of_class(found[r[0]])", new="", suites=H,
         rule="95: an ability stands in ONE place"),
    dict(id="p95-fold", file="wp/ui/ns_rows.py", old="        self.unfolded ^= {key}\n", new="", suites=H, rule="95.5: one row for each ability, its text folded"),
    dict(id="p95-four", file="wp/ui/sheet_window.py", old="four = is_new(self.win) and", new="four = False and", suites=H, rule="95.8: four columns, everything on one screen"),
    dict(id="p95-injury-price", file="wp/ui/ns_life.py", old='"enabled": have >= need[sv]', new='"enabled": True', suites=H, rule="a price that cannot be paid = grey"),
    dict(id="p95-morale", file="wp/model/summons.py", old="if cr.morale_on else []", new="if True else []", suites=P, rule="95.4 [OWNER 21:14]: the ticks are off at first"),
    dict(id="p95-pain", file="wp/model/summons.py", old="pn.penalty_bonus(cr.pain)", new="pn.penalty_bonus(body.pain_total(ch))", suites=P,
         rule="95.4 [OWNER 21:14]: pain = its own"),
    dict(id="p95-harmless", file="wp/app/roll_lines.py", old='if "harmless" not in x.lower())', new="if True)", suites=L, rule="Q697: a harmless save = no DC in the chat"),
    dict(id="p95-form-width", file="wp/ui/form_dialog.py", old="        self.scroll.setMinimumWidth(int(min(need + bar, most)))\n", new="", suites=Z, rule="point 8: no sideways scrolling in a form"),
    dict(id="p95-only-save", file="wp/ui/create_dialog.py", old="        self.take.setChecked(take)\n        return self.save()", new="        self.take.setChecked(True)\n        return self.save()", suites=Z,
         rule="C12: 'Only save' takes nothing"),
    dict(id="p95-money", file="wp/ui/ns_things.py", old='return self.say(self._tr("gear.money_bad")) if value is None else', new="return", suites=Z, rule="the money is a number, words are refused"),
    dict(id="p95-ask-back", file="wp/ui/ns_confirm.py", old="        app.installEventFilter(self) if on else app.removeEventFilter(self)\n", new="", suites=R,
         rule="95.6 [OWNER]: a press beside takes the question back"),
]
