"""Break registry: package 83 (special attacks, styles, actions spent, the standard maneuvers, the outer ring)."""
SC, RA, HP = "wp/commands/special_cmds.py", "wp/app/radial.py", "wp/model/hit_parts.py"
ENG = ("model/test_p83d.py",)
GEO = ("model/test_p83i.py",)
STEP = '    draft["steps"].append({"key": draft["counter"], "cmd": command, "params": params, "of": of, "section": section})'

ENTRIES = [
    dict(id="p83-stance", file=SC, old="    if spc.NEEDS_STANCE in view.reasons:", new="    if False:", suites=ENG,
         rule="C: a special attack of a stance does not work without it"),
    dict(id="p83-price-taken", file=SC, old="            ch = rst.put(ch, p.kind, p.have - p.need)", new="            pass",
         suites=ENG, rule="C2: the press pays the price"),
    dict(id="p83-price-refused", file=SC, old="        if p.have < p.need:", new="        if False:", suites=ENG,
         rule="C2: what cannot be paid is refused and nothing is taken"),
    dict(id="p83-extra-iteration", file=SC, old="        count += 1\n        new = replace(new, iterative_count=count)",
         new="        count += 1 + spc.extras(ch, m)\n        new = replace(new, iterative_count=count)", suites=ENG,
         rule="C: an extra strike does not move the iteration"),
    dict(id="p83-extra-penalty", file="wp/app/roll_text.py", old='shown["to_hit"] = row["to_hit"] + extra_hit',
         new='shown["to_hit"] = extra_hit', suites=("ui/test_p83e.py",),
         rule="C: the number of an extra strike is added to the penalty, never instead of it"),
    dict(id="p83-actions-outside", file="wp/commands/action_cmds.py", old="    if n <= 0 or not ch.in_combat:",
         new="    if n <= 0:", suites=("model/test_p83c.py",), rule="B3: out of combat no action is spent"),
    dict(id="p83-own-level", file="wp/model/stance_view.py",
         old="    return feat.source != OWN_SOURCE or feat.class_level <= ch.level", new="    return True",
         suites=("ui/test_p83b.py",), rule="A8: an own ability of a higher level does not count yet"),
    dict(id="p83-own-lost", file="wp/app/creation.py", old=STEP,
         new='    draft["steps"] += [] if command == "add_own_ability" else [{"key": draft["counter"], "cmd": command,\n'
             '                        "params": params, "of": of, "section": section}]',
         suites=("ui/test_p83b.py",), rule="A8: an own ability stays in the draft"),
    dict(id="p83-special-lost", file="wp/app/creation.py", old=STEP,
         new='    draft["steps"] += [] if command == "add_maneuver" else [{"key": draft["counter"], "cmd": command,\n'
             '                        "params": params, "of": of, "section": section}]',
         suites=("ui/test_p83e.py",), rule="C: an own special attack is a choice of the draft"),
    dict(id="p83-taken-after-percent", file=HP,
         old='dm.reduce_part(dm.DamagePart(row.amount + extra, ""), one), key',
         new='dm.reduce_part(dm.DamagePart(row.amount, ""), one) + extra, key', suites=("model/test_p81c.py",),
         rule="A4: damage taken joins before every reduction, never after the percent"),
    dict(id="p83-far-cell", file=RA, old="    if far > ring.outer + (BAND + BEYOND) * f:", new="    if False:", suites=GEO,
         rule="F4: a throw beyond the ring presses the inner item, never a cell"),
    dict(id="p83-ring-held", file=RA, old="    if held is not None and far >= ring.outer - BACK * f:",
         new="    if False:", suites=GEO, rule="F4: in the band the sector is held, moving along never jumps"),
    dict(id="p83-weapon-bonus", file="wp/model/standard.py",
         old='total += wpn.mastery_flat(rec.group_picks(ch, record.group))["attack"] + av.qualification(ch, record, it)',
         new="total += av.qualification(ch, record, it)", suites=("model/test_p83g.py",),
         rule="E3: with an armed thing the mastery bonus of its group counts"),
]
