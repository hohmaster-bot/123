"""Break registry: package 87A (the rows of the downtime, the course per exchange, old settings; attack and damage as two
throws, the movement, the wheel of the attacks)."""
D = ("ui/test_p87d.py",)
A = ("app/test_p87d.py",)
W = ("ui/test_p87w.py",)

ENTRIES = [
    dict(id="p87-course-common", file="wp/model/attention.py", old="    return ch.attention_course + own(ch, exchange)",
         new="    return ch.attention_course + sum(ch.attention_courses.values())", suites=D,
         rule="R: a course helps only its own exchange"),
    dict(id="p87-course-old-lost", file="wp/model/attention.py", old="    return ch.attention_course + own(ch, exchange)",
         new="    return own(ch, exchange)", suites=D, rule="R: courses bought before go on counting for every exchange"),
    dict(id="p87-downtime-cut", file="wp/ui/action_rows.py", old="        line = FlowLayout(holder)\n",
         new="        from PySide6.QtWidgets import QHBoxLayout\n        line = QHBoxLayout(holder)\n", suites=D,
         rule="R: every button of the downtime is inside the visible part at every width"),
    dict(id="p87-old-settings", file="wp/settings/store.py", old="    return FrozenDict(dict(gone, **{k: v for k, v in prof.items() if v is not None})) if gone else prof",
         new="    return prof", suites=("ui/test_p87r.py",),
         rule="R: a field missing in old settings gets its default in one place"),
    dict(id="p87-x2-no-brackets", file="wp/app/roll_text.py", old='return "(%s)*%d" % (text, TWICE)',
         new='return "%s*%d" % (text, TWICE)', suites=A, rule="M6a: the x2 takes the whole damage: brackets"),
    dict(id="p87-crit-doubles", file="wp/app/strikes.py", old="out.append(rt.damage(tr, row, mods_of(chosen),",
         new="out.append(rt.damage(tr, row, mods_of(chosen)._replace(double=crit or mods_of(chosen).double),", suites=A,
         rule="M6a: a crit multiplies no damage"),
    dict(id="p87-miss-paid", file="wp/app/strikes.py", old='        if n in now["missed"] if only is None else n != only:\n            continue\n', new="", suites=A,
         rule="M6a: the damage of a strike that missed is neither thrown nor paid"),
    dict(id="p87-damage-now", file="wp/app/strikes.py", old="line.command, line.params, line.before)",
         new="line.command, line.params, session.character)", suites=A,
         rule="M3, M6a: the numbers are those of the moment of the attack; the movement inside a technique is not for itself"),
    dict(id="p87-boost-twice", file="wp/commands/strike_cmds.py", old="            s = ef.deactivate(s)\n", new="", suites=A,
         rule="M6c: a switch with a price goes off after its throw (else the next damage pays it again)"),
    dict(id="p87-key-twice", file="wp/ui/strike_wheel.py", old="        if self.acted or got is None", new="        if got is None",
         suites=W, rule="M6b: after a click letting the key go throws nothing more"),
    dict(id="p87-middle-release", file="wp/ui/strike_wheel.py", old=" or self.spot.zone == sw.MIDDLE or QApplication",
         new=" or QApplication", suites=W, rule="M6b: letting the key go over the middle does nothing"),
    dict(id="p87-new-round", file="wp/model/movement.py", old="moves_last_round=ch.moves_round, moves_round=0",
         new="moves_last_round=0, moves_round=0", suites=("model/test_p87m.py",), rule="M1: a new round: last = this, this = 0"),
]
