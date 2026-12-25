"""Break registry: package 87B (the double attack, the new wheel of the attacks)."""
T = ("model/test_p87b_twf.py",)
W = ("ui/test_p87w.py",)
G = ("app/test_p87w.py",)
Y = ("model/test_p87b_styles.py",)
Q = ("ui/test_p87b_quick.py",)

ENTRIES = [
    dict(id="p87b-light-second-only", file="wp/model/twf.py", old="for x in (main_item, _item(ch, off_rec.item)) if is_light(x)]",
         new="for x in (_item(ch, off_rec.item),) if is_light(x)]", suites=T, rule="13: one light weapon of the two is enough"),
    dict(id="p87b-staff-half", file="wp/model/twf.py", old="                               grip=av.ONE, stat=main_rec.stat)",
         new="                               grip=av.OFF, stat=main_rec.stat)", suites=T,
         rule="13: both ends of a double weapon do the full Str"),
    dict(id="p87b-one-part", file="wp/app/strike_wheel.py", old="    wide = (b - a) / max(1, len(parts))",
         new="    wide = (b - a) / 2", suites=G, rule="8: the one part that is left is as wide as the cell"),
    dict(id="p87b-ring-damage-only", file="wp/app/strike_wheel.py", old=" if b.hit else (HURT,)))", new="))", suites=G,
         rule="8: only what a boost changes has a part"),
    dict(id="p87b-both-unpaid", file="wp/commands/attack_cmds.py", old="    if sids:  ", new="    if False:  ", suites=W,
         rule="8: what a boost costs is paid by the press that throws it"),
    dict(id="p87b-both-one-throw", file="wp/ui/roll_copy.py", old="    text = rt.NL.join(x for x in (text, hurt) if x)\n    ",
         new="    ", suites=W, rule="8: the big part = the attack and the damage at once"),
    dict(id="p87b-need-of-thing", file="wp/model/mastery.py", old="    return it.required_level if level is None else level\n",
         new="    return it.required_level\n", suites=Y, rule="7: the needed level belongs to the pair style + weapon"),
    dict(id="p87b-list-unread", file="wp/model/mastery.py", old="    return own + tuple(e.gid for e in ch.weapons",
         new="    return own or tuple(e.gid for e in ch.weapons", suites=Y, rule="7: a style names the weapons that fit it"),
    dict(id="p87b-style-first", file="wp/model/mastery.py", old="key=lambda w: (not unskilled(ch, w, it), level(ch, w)))",
         new="key=lambda w: (0, level(ch, w)))", suites=Y, rule="7: by itself the best way without the -4"),
    dict(id="p87b-potion-refused", file="wp/commands/item_cmds.py", old="    if it.on_use_status and st is None:    # package 87B",
         new="    if it.on_use_status and st is None:\n        raise CommandError('x', 'not_found')\n    if False:  # package 87B",
         suites=Q, rule="11: a potion is drunk, whatever its status"),
    dict(id="p87b-arm-keeps", file="wp/commands/arm_cmds.py", old="    ch, gone = _room(ch, it, side)", new="    gone = ()", suites=Q,
         rule="12: what is in the way goes into the bag"),
    dict(id="p87b-cmb-elsewhere", file="wp/app/special_rows.py", old='sp.roll == "" or m.required_group', new='sp.roll == "" and m.required_group',
         suites=W, rule="4: a technique of a style that rolls the combat maneuver is an attack of its weapon"),
]
