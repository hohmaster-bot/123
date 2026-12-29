"""Queue task 70 (package 99): the breaks of the price of a cast and of the builder of own things."""
C = ("model/test_p99_cast.py",)
ENTRIES = [
    dict(id="p99-split", file="wp/rules_data/cast_times.json", old='"preset": "complete_round", "split": "full_round"', new='"preset": "full_round"', suites=C,
         rule="[OWNER 29 Dec 21:27] one round = 4 actions, split over the rounds"),
    dict(id="p99-peace", file="wp/commands/combat_cmds.py", old="    if not ch.in_combat:                       # owner 29 Dec", new="    if False:                       # owner 29 Dec",
         suites=C, rule="[OWNER 29 Dec 21:29] outside a fight a cast adds no overload"),
    dict(id="p99-long", file="wp/model/cast_time.py", old=" if price.long or price.rounds > 1 else price.actions", new=" if price.rounds > 1 else price.actions", suites=C,
         rule="minutes and hours: the highest overload, 4"),
    dict(id="p99-come", file="wp/commands/combat_cmds.py", old=" if not longer else (new, cast_more.call(new, calls)[1])", new="", suites=C,
         rule="the creatures come when the cast is finished"),
    dict(id="p99-over", file="wp/commands/gear_cmds.py", old="actions_current=None, casting={})", new="actions_current=None)", suites=C,
         rule="the end of the fight clears an unfinished cast"),
]
F = ("ui/test_p99_forms.py",)
ENTRIES += [
    dict(id="p99-search", file="wp/app/effect_targets.py", old="    exact = [x for r, _i, x in ranked if r == 0]\n    return rows, exact[0] if len(exact) == 1 else rows[0] if len(rows) == 1 else None",
         new="    return rows, rows[0] if rows else None", suites=F, rule="several fit = none is taken silently"),
    dict(id="p99-cond", file="wp/app/condition_words.py", old="        out.append((kind, arg) if good else (AS_IS, part))", new="        out += [(kind, arg)] if good and kind else []",
         suites=F, rule="a condition the list does not know is kept"),
    dict(id="p99-kind", file="wp/app/create.py", old="            out[\"wkind\"] = eid\n", new="            pass\n", suites=F, rule="a weapon made of a longsword counts as a longsword"),
    dict(id="p99-price", file="wp/ui/create_dialog.py", old="if n > 0 and day <= 0 and decade <= 0 else \"\"", new="if False else \"\"", suites=F,
         rule="+N without a price of activation is said"),
    dict(id="p99-raw", file="wp/ui/form_dialog.py", old="if forms.is_data(self.form, f):", new="if False:", suites=F, rule="raw data of an ability is read, not typed"),
]
