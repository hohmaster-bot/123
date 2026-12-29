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
W, O, K = ("model/test_p99_follow.py",), ("ui/test_p99_own.py",), ("ui/test_p99_card.py",)
ENTRIES += [
    dict(id="p99-state", file="wp/commands/entry_follow.py", old="    return most if have == was else min(have, most)", new="    return most", suites=W, rule="what is left of the charges stays when the entry changes"),
    dict(id="p99-hand", file="wp/commands/entry_follow.py", old="    if not force and now != old:\n        return now ", new="    if False:\n        return now ", suites=W,
         rule="what the player changed by hand on the sheet stays"),
    dict(id="p99-friend", file="wp/app/sharing.py", old="    main.pop(FRIEND, None) ", new="    main.get(FRIEND, None) ", suites=W, rule="the mark 'from a friend' does not travel on"),
    dict(id="p99-play", file="wp/ui/create_dialog.py", old=" and not own_things.is_own(win.session, kind, oid):", new=":", suites=O, rule="an own entry is edited in the play too"),
    dict(id="p99-left", file="wp/app/own_things.py", old="if _mark(k, e) not in left)", new="if True)", suites=O, rule="a copy that was left is not offered again until the entry changes"),
    dict(id="p99-confirm", file="wp/app/own_card.py", old='"1d20%+d" % (r["to_hit"] + rt.confirm_bonus(r))', new='"1d20%+d" % r["to_hit"]', suites=K, rule="combat.md Crit: x3 confirms with +4, x4 with +8"),
    dict(id="p99-slot", file="wp/app/own_card.py", old='for k in ("slot", "base_buff", "consumable")):', new='for k in ("slot", "base_buff", "consumable", "name")):', suites=K,
         rule="a bonus of a thing without a place on the doll does nothing: it is said"),
    dict(id="p99-same", file="wp/app/own_card.py", old="    out += _buttons(entry) + _pools(entry)", new="    out += _pools(entry)", suites=K, rule="a button that does nothing is said"),
]
G, V = ("model/test_p99_gives.py",), ("ui/test_p99_gives_ui.py",)
ENTRIES += [
    dict(id="p99-others", file="wp/model/press_status.py", old="effects=() if others else tuple(", new="effects=tuple(", suites=G, rule="a status on somebody else changes no number of the hero"),
    dict(id="p99-attack-others", file="wp/commands/special_cmds.py", old='others = entry.pop("whom", "") == press_status.OTHERS', new='others = entry.pop("whom", "") == "-"', suites=G,
         rule="the same for a special attack"),
    dict(id="p99-grow", file="wp/app/grow_words.py", old="if a <= level), 0))", new="if a < level), 0))", suites=G, rule="from level N = from that level on"),
    dict(id="p99-worn", file="wp/model/thing_sources.py", old=" and (itm.worn(it) or it.base_buff)", new="", suites=G, rule="a thing brings its special attack only while it is worn, held or a base buff"),
    dict(id="p99-while-on", file="wp/model/thing_sources.py", old=" and (not it.maneuvers_on or itm.item_active(it))", new="", suites=G, rule="... and only while activated when it says so"),
    dict(id="p99-press-box", file="wp/ui/own_ability_dialog.py", old="self.gives_part.setVisible(button)", new="self.gives_part.setVisible(True)", suites=V, rule="only a button gives a status"),
]
