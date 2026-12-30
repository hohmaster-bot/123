"""Break registry: package 87B (the double attack, the new wheel of the attacks)."""
T = ("model/test_p87b_twf.py",)
W = ("ui/test_p87w.py",)
G = ("app/test_p87w.py",)
Y = ("model/test_p87b_styles.py",)
Q = ("ui/test_p87b_quick.py",)
E = ("ui/test_p87b_ease.py",)
L = ("model/test_p87b_log.py",)
R = ("model/test_p87b_row.py",)
B = ("model/test_p87b_brings.py",)

ENTRIES = [
    dict(id="p87b-light-second-only", file="wp/model/twf.py", old='for x in (main_item, _item(ch, off_rec.item, off_rec.group)) if',
         new='for x in (_item(ch, off_rec.item, off_rec.group),) if', suites=T, rule="13: one light weapon of the two is enough"),
    dict(id="p87b-staff-half", file="wp/model/twf.py", old="                               grip=av.ONE, stat=main_rec.stat)",
         new="                               grip=av.OFF, stat=main_rec.stat)", suites=T,
         rule="13: both ends of a double weapon do the full Str"),
    dict(id="p87b-one-part", file="wp/app/strike_wheel.py", old="    wide = (b - a) / max(1, len(parts))",
         new="    wide = (b - a) / 2", suites=G, rule="8: the one part that is left is as wide as the cell"),
    dict(id="p87b-ring-damage-only", file="wp/app/strike_wheel.py", old=" if b.hit else (HURT,)))", new="))", suites=G,
         rule="8: only what a boost changes has a part"),
    dict(id="p87b-both-unpaid", file="wp/commands/attack_cmds.py", old="    if sids:  ", new="    if False:  ", suites=W,
         rule="8: what a boost costs is paid by the press that throws it"),
    dict(id="p87b-both-one-throw", file="wp/ui/roll_copy.py", old="    text = rt.NL.join(x for x in (text, hurt) if x)\n    what",
         new="    what", suites=W, rule="8: the big part = the attack and the damage at once"),
    dict(id="p87b-need-of-thing", file="wp/model/mastery.py", old="    return it.required_level if level is None else level\n",
         new="    return it.required_level\n", suites=Y, rule="7: the needed level belongs to the pair style + weapon"),
    dict(id="p87b-list-unread", file="wp/model/mastery.py", old="    return own + tuple(e.gid for e in ch.weapons",
         new="    return own or tuple(e.gid for e in ch.weapons", suites=Y, rule="7: a style names the weapons that fit it"),
    dict(id="p87b-style-first", file="wp/model/mastery.py", old='key=lambda w: (not unskilled(ch, of[w], it), level(ch, of[w])))', new='key=lambda w: (0, level(ch, of[w])))',
         suites=Y, rule="7: by itself the best way without the -4"),
    dict(id="p87b-potion-refused", file="wp/commands/item_cmds.py", old="    if it.on_use_status and st is None:    # package 87B",
         new="    if it.on_use_status and st is None:\n        raise CommandError('x', 'not_found')\n    if False:  # package 87B",
         suites=Q, rule="11: a potion is drunk, whatever its status"),
    dict(id="p87b-arm-keeps", file="wp/commands/arm_cmds.py", old="    ch, gone = _room(ch, it, side)", new="    gone = ()", suites=Q,
         rule="12: what is in the way goes into the bag"),
    dict(id="p87b-cmb-elsewhere", file="wp/app/special_rows.py", old='sp.roll == "" or m.required_group', new='sp.roll == "" and m.required_group',
         suites=W, rule="4: a technique of a style that rolls the combat maneuver is an attack of its weapon"),
    dict(id="p87b-row-moves", file="wp/ui/tab_gear.py", old="self.layout().indexOf(self.table) + 1, self.picked)", new="self.layout().indexOf(self.table), self.picked)",
         suites=Q, rule="11: a pressed row stays under the mouse"),
    dict(id="p87b-focus-cut", file="wp/theme/qss.py", old="float(out[\"pad_small\"]) + border - ring", new="float(out[\"pad_small\"])",
         suites=("ui/test_p87b_small.py",), rule="B-0: the ring of the focus takes no letter of a small button"),
    dict(id="p87b-status-words", file="wp/storage/entry_fill.py", old="if r.source == feat.source and getattr(r, key) in had[coll][1]", new="if False and getattr(r, key) in had[coll][1]",
         suites=B, rule="B-0: a status of an older file learns the new words of its entry"),
    dict(id="p87b-stand-off", file="wp/app/status_list.py", old="if (r.active or r.standing) and not r.hidden)", new="if r.active and not r.hidden)",
         suites=E, rule="10: a switchable status of the class stays in sight when it is off"),
    dict(id="p87b-log-id", file="wp/commands/journal.py", old="        if tail in index:\n            return index[tail]\n", new="", suites=L,
         rule="B-0: the log shows names, never ids"),
    dict(id="p87b-row-spell", file="wp/commands/combat_cmds.py", old="        new, info = throws.after(new, sp.hit, sp.counts_attack, info)", new="        pass",
         suites=R, rule="B-0: a spell with a roll to hit moves the row of attacks"),
    dict(id="p87b-row-penalty", file="wp/model/throws.py", old="    return itv.penalty(ch) if is_attack(hit, counts) else 0", new="    return 0",
         suites=R, rule="B-0: it takes the present penalty"),
    dict(id="p87b-class-feat", file="wp/commands/catalog_take_cmds.py", old="    granted = _granted(ch, a, grants, source=source) ", new="    granted = () ",
         suites=B, rule="B-0: a class brings the feat its text gives"),
    dict(id="p87b-right-click", file="wp/ui/roll_copy.py", old="isinstance(owner, QAbstractScrollArea) and owner.viewport() is widget", new="False",
         suites=Q, rule="11: the real right button on a row of a table opens the menu"),
    dict(id="p87b-creation-undo", file="wp/app/creation_session.py", old="            self.past.append(self.kept)\n", new="", suites=("core/test_p87b_gm.py",),
         rule="14: the creation has an undo too"),
]
