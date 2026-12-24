"""Break registry: package 85 (a weapon with its own name continues its style, the morale of the state line, the three
styles of Ranniag, the sixth organisation, the goods of the shops)."""
CH, MS, RC = "wp/model/character.py", "wp/model/mastery.py", "wp/model/records.py"
NAMED = ("model/test_p85a.py",)
STY = ("model/test_p85b.py",)
GOODS = ("model/test_p85c.py",)
GS = "wp/model/group_sources.py"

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
    dict(id="p85-until-level", file=GS, old="            if _over(ch, gid, m):\n                continue",
         new="            if False:\n                continue", suites=STY,
         rule="A1: an improved technique replaces the earlier one (until_level)"),
    dict(id="p85-style-rules", file="wp/model/maneuver_records.py",
         old="        return not self.module or ch.mechanics.mid == self.module", new="        return True", suites=STY,
         rule="A: nothing of a style of Ranniag is active in another rule set"),
    dict(id="p85-combat-start", file="wp/commands/gear_cmds.py",
         old="pool_cmds.start_numbers(pool_cmds.restore_by(ch, pool_cmds.COMBAT_START))",
         new="pool_cmds.restore_by(ch, pool_cmds.COMBAT_START)", suites=STY,
         rule="A1: a counter is set to its number when a fight starts (Iskra 0, a master 3)"),
    dict(id="p85-fist-of-style", file="wp/model/maneuver_view.py",
         old="(not m.required_tags or _of_fist_style(ch, m))", new="not m.required_tags", suites=STY,
         rule="A5: the bare hand works in Me liquescit"),
    dict(id="p85-die-set", file="wp/model/special.py", old="    if sp.die_set and sp.damage_mode in (WEAPON, PLUS):",
         new="    if False:", suites=STY, rule="A4: the siege weapon rolls 1d12"),
    dict(id="p85-brand-not-coming", file="wp/commands/catalog_take_cmds.py",
         old="    after, org = org_cmds.taken(after, dict(organisation))", new="    return after", suites=GOODS,
         rule="B: the brand comes with the thing of a shop"),
    dict(id="p85-brand-words", file="wp/commands/catalog_take_cmds.py",
         old="    if not rs.brand_line(after):          # package 85: in another rule set only the words stay",
         new="    if False:", suites=GOODS, rule="B: in another rule set only the words of the brand stay"),
    dict(id="p85-sr-adds", file="wp/model/defense_view.py",
         old="    return max([0, stg.value(ch, SR) - sum(alone)] + alone)", new="    return max(0, stg.value(ch, SR))",
         suites=GOODS, rule="B0: SR of a brand replaces a smaller one, never adds"),
    dict(id="p85-press-scrolls", file="wp/ui/components.py", old="        f.clearFocus()", new="        pass",
         suites=("ui/test_p85d.py",), rule="a press never scrolls the list of attacks away"),
]
