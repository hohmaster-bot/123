"""Queue task 60: the breaks of the answers Q705-Q710, of "Sell" and "Repair", of the tree of the feats."""
T, Z = ("model/test_p96r_time.py",), ("model/test_p96r_size.py",)
ENTRIES = [
    dict(id="p98f-immediate", file="wp/rules_data/cast_times.json", old='"reactions": 1, "overload": 1}', new='"reactions": 1, "overload": 2}', suites=T,
         rule="Q705: the overload of an immediate spell counts 1"),
    dict(id="p98f-hide", file="wp/core/ac.py", old="            values[t] += 0 if touch or _blocked(inp, bo.NATURAL) else inp.natural_bonus\n", new="", suites=Z,
         rule="Q710: the natural armor of a spell is added to the own one"),
    dict(id="p98f-hide-largest", file="wp/model/derived_view.py", old="natural_bonus=max([0] + [n for _src, n, _note in stg.entries(ch, \"natural_armor_bonus\")])",
         new="natural_bonus=sum([0] + [n for _src, n, _note in stg.entries(ch, \"natural_armor_bonus\")])", suites=Z, rule="Q710: of two such spells the larger counts"),
    dict(id="p98f-sr", file="wp/model/defense_view.py", old="e.stacks and e.note != REPLACE)", new="e.note != REPLACE)", suites=Z,
         rule="Q709: the spell resistance of two sources: the larger"),
]
