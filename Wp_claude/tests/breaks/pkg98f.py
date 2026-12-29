"""Queue task 60: the breaks of the answers Q705-Q710, of "Sell" and "Repair", of the tree of the feats."""
T, Z = ("model/test_p96r_time.py",), ("model/test_p96r_size.py",)
M, W = ("model/test_p98f_shop.py",), ("ui/test_p98f_shop_ui.py",)
ENTRIES = [
    dict(id="p98f-immediate", file="wp/rules_data/cast_times.json", old='"reactions": 1, "overload": 1}', new='"reactions": 1, "overload": 2}', suites=T,
         rule="Q705: the overload of an immediate spell counts 1"),
    dict(id="p98f-hide", file="wp/core/ac.py", old="            values[t] += 0 if touch or _blocked(inp, bo.NATURAL) else inp.natural_bonus\n", new="", suites=Z,
         rule="Q710: the natural armor of a spell is added to the own one"),
    dict(id="p98f-hide-largest", file="wp/model/derived_view.py", old="natural_bonus=max([0] + [n for _src, n, _note in stg.entries(ch, \"natural_armor_bonus\")])",
         new="natural_bonus=sum([0] + [n for _src, n, _note in stg.entries(ch, \"natural_armor_bonus\")])", suites=Z, rule="Q710: of two such spells the larger counts"),
    dict(id="p98f-sr", file="wp/model/defense_view.py", old="e.stacks and e.note != REPLACE)", new="e.note != REPLACE)", suites=Z,
         rule="Q709: the spell resistance of two sources: the larger"),
    dict(id="p98f-sell", file="wp/commands/shop_cmds.py", old="    return dc.price(price * SELL / sw.PCT)", new="    return dc.price(price)", suites=M,
         rule="Q673: selling gives 20 % of the price"),
    dict(id="p98f-repair", file="wp/commands/shop_cmds.py", old="itm.with_hp(it, itm.hp_max(it, dv.picks(ch, it)))", new="itm.with_hp(it, it.hp_current + 1)", suites=M,
         rule="Q673: a repair makes the HP full"),
    dict(id="p98f-pack", file="wp/app/gear_data.py", old="    return price * it.quantity / max(1, int(entry.get(\"quantity\") or 1)) if price else None",
         new="    return price * it.quantity if price else None", suites=M, rule="Q673: a pile is worth its share of the pack"),
    dict(id="p98f-ask", file="wp/ui/tab_gear.py", old="if key == \"sell\" and gd.has_charges(it) and win is not None", new="if False and win is not None", suites=W,
         rule="task 60 B: a thing with charges is sold after a question"),
]
