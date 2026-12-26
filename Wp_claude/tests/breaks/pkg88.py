"""Breaks of package 88: the scout, the ranger, extra damage of an attack."""
PA = ["app/test_p88a.py"]
PB = ["model/test_p88b.py", "model/test_p88k.py"]
PR = ["model/test_p88r.py", "model/test_p88c.py"]

ENTRIES = [
    dict(id="p88-own", file="wp/app/strikes.py", old="line.command, line.params, line.before)", new="line.command, line.params, session.character)", suites=PA, rule="the movement of a technique does not count for its own die"),
    dict(id="p88-max", file="wp/model/gauge.py", old="return max(have, min(pv.max_of(ch, p), have + change))", new="return have + change",
         suites=PB, rule="the pace never goes above its maximum"),
    dict(id="p88-still", file="wp/model/gauge.py", old="    if over and not before.moves_round:", new="    if False:", suites=PB,
         rule="a round without a movement takes the whole pace"),
    dict(id="p88-grey", file="wp/model/strike.py", old="and not grey(now, then, s)", new="", suites=PA, rule="a grey extra damage adds nothing"),
    dict(id="p88-largest", file="wp/model/strike.py", old='best[s.strike["one_of"]] is s)', new="True)", suites=PA + PR,
         rule="of several enemies only the largest bonus counts"),
    dict(id="p88-upto", file="wp/model/group_gift.py", old="        got = min(got, int(upto))", new="        pass", suites=PR,
         rule="the gift of the professionalism ends at Expert 2"),
    dict(id="p88-covered", file="wp/model/strike.py", old=" and not covered(now, s)]", new="]", suites=PA,
         rule="a status that is on already is not counted again by the cell"),
    dict(id="p88-anew", file="wp/model/pool_sources.py", old="    want = {ref: g for ref, g in grants(ch).items() if ref.startswith(\"%s:%s:\" % (kind, oid))}",
         new="    want = {}", suites=PR, rule="a mode chosen again starts anew"),
]
