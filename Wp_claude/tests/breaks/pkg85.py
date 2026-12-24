"""Break registry: package 85 (a weapon with its own name continues its style, the morale of the state line, the three
styles of Ranniag, the sixth organisation, the goods of the shops)."""
CH, MS, RC = "wp/model/character.py", "wp/model/mastery.py", "wp/model/records.py"
NAMED = ("model/test_p85a.py",)

ENTRIES = [
    dict(id="p85-named-old-parents", file=CH, old="                out[wid] = replace(out[wid], parents=tuple(it.groups))",
         new="                pass", suites=NAMED,
         rule="0.1: the parents of a named weapon are the groups the thing has now (not the old style)"),
    dict(id="p85-pick-twice", file=MS, old="        if p.slot in used or p.slot > top or not wpn.repeats_ok(have + [p]):",
         new="        if p.slot > top:", suites=NAMED, rule="0.1: never both picks of one slot, no bonus twice"),
    dict(id="p85-named-no-level", file=MS, old="    return max(got, own_level(ch, base)) if base else got",
         new="    return got", suites=NAMED, rule="0.1: the level is the larger of its own and the continued group's"),
    dict(id="p85-morale-scale", file="wp/ui/state_line.py",
         old='MORALE: (pl.signed(session.view("combat")["morale"]["bonus"]), ""),',
         new='MORALE: (pl.signed(session.view("combat")["morale"]["scale"]), ""),', suites=("ui/test_p70e.py",),
         rule="0.2: the state line shows the bonus that works on the rolls"),
]
