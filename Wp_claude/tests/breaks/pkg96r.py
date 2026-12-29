"""Queue task 40: the breaks of the price of a cast, the temporary HP that do not add up, the steps of size and of the weapon die."""
T, H = ("model/test_p96r_time.py",), ("model/test_p96r_temp.py",)
ENTRIES = [
    dict(id="p96r-swift", file="wp/rules_data/cast_times.json", old='"words": ["swift", "shift", "\u0431\u044b\u0441\u0442\u0440"], "preset": "shift"',
         new='"words": ["swift", "shift", "\u0431\u044b\u0441\u0442\u0440"], "preset": "standard"', suites=T, rule="[OWNER 28 Dec 12:43] a swift spell costs EXACTLY 1 action"),
    dict(id="p96r-immediate", file="wp/commands/cast_more.py", old="    ch, info = press_cmds.pay_reactions(ch, price.reactions, info)\n", new="", suites=T,
         rule="an immediate spell costs a reaction"),
    dict(id="p96r-overload", file="wp/commands/combat_cmds.py", old="    x = cast_time.overload_actions(sp) if cast_actions is None else cast_actions\n",
         new="    x = 2\n", suites=T, rule="classes_magic.md: X of the overload = the casting time in actions"),
    dict(id="p96r-temp-adds", file="wp/core/temp_hp.py", old="    return max([0] + [int(n) for n in alone]) + ", new="    return sum(int(n) for n in alone) + ", suites=H,
         rule="[OWNER 28 Dec 17:05] temporary HP of different sources do not add up"),
    dict(id="p96r-temp-overlap", file="wp/core/temp_hp.py", old="    return off, [max(0, n - off) for n in alone], out", new="    return off, [n if n < max(alone) else max(0, n - off) for n in alone], out",
         suites=H, rule="they lie over each other: a smaller one does not come back after the larger is spent"),
    dict(id="p96r-temp-held", file="wp/commands/trigger_cmds.py", old="        if held is not None:\n", new="        if False:\n", suites=H,
         rule="the thrown temporary HP belong to the status and end with it"),
    dict(id="p96r-temp-whole", file="wp/commands/status_temp.py", old="    if not new or not ch.temp_hp_spent:\n", new="    if True:\n", suites=H,
         rule="a status started again is whole, whatever was spent of it before"),
    dict(id="p96r-dice-split", file="wp/catalog/item_fields.py", old='        d.update(dice=str(v["dice"]), value=', new='        d.update(value=', suites=H,
         rule="a die inside an effect is never a silent 0"),
    dict(id="p96r-dr-stacks", file="wp/core/effects.py", old="    if uses_stacks(status):\n        return tuple(", new="    if False:\n        return tuple(", suites=H,
         rule="a DR that grows with the stacks is read with them"),
]
