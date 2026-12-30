"""Queue task 84 (package 102): the breaks of the class tables, of learning inside one group, of the answers and of the windows."""
C, W, Q = ("model/test_p102_class.py",), ("model/test_p102_ways.py",), ("model/test_p102_answers.py",)
U, G, T = ("ui/test_p102_creation.py",), ("ui/test_p102_catalog.py",), ("ui/test_p102_things.py",)

ENTRIES = [
    dict(id="p102-typed", file="wp/commands/class_cmds.py", old="        if ch.class_info.typed_numbers and any(getattr(ci, k) for k in NUMBERS):", new="        if False:",
         suites=C, rule="A3: an old hero with typed numbers keeps them"),
    dict(id="p102-own-class", file="wp/commands/class_cmds.py", old="        ci = replace(ci, typed_numbers=False, bab_growth=bab_growth or MEDIUM, saves=rows)", new="        pass",
         suites=C, rule="A3: the numbers of an own class follow its words"),
    dict(id="p102-skill", file="wp/model/ability_choice.py", old=" + list(_every_skill())", new="", suites=C, rule="A5: any skill, not only those of the sheet"),
    dict(id="p102-one-group", file="wp/model/mastery.py", old="    wids += list(way_nodes(ch, it, gid))                 # package 102, A12: only the nodes of THIS group",
         new="    wids += [e.gid for e in ch.weapons if way_group(e.gid)]", suites=W, rule="A12: a weapon learned in one group gives nothing in another"),
    dict(id="p102-kind-scale", file="wp/rules_data/constants.json", old='"weapons.kind_scale", "value": 2', new='"weapons.kind_scale", "value": 1', suites=W, rule="A12: a kind of weapon costs twice a named one"),
    dict(id="p102-best", file="wp/model/mastery.py", old="    return max(got, level(ch, base)) if base else got", new="    return got + level(ch, base) if base else got",
         suites=W, rule="A12: the best of the nodes, never their sum"),
    dict(id="p102-waits", file="wp/commands/combat_cmds.py", old="    if names and longer:                       # package 102", new="    if False:                       # package 102",
         suites=Q, rule="C1: a buff of one round begins when the cast is finished"),
    dict(id="p102-another", file="wp/commands/item_cmds.py", old="    if who and not it.for_others:", new="    if False:", suites=Q, rule="C2: only with the tick a thing works on another"),
    dict(id="p102-full", file="wp/ui/creation_class.py", old="chosen, lambda lay, found=abilities: self.told(lay, found), not why, why))",
         new="chosen, lambda lay, found=abilities: self.told(lay, found), True, why))", suites=U, rule="A5: the counter never passes its maximum"),
    dict(id="p102-calm", file="wp/ui/creation_widgets.py", old="        if held is not None and not held.property(STRUCTURE)", new="        if False and not held.property(STRUCTURE)",
         suites=U, rule="A2: nothing is made anew while a field has the cursor"),
    dict(id="p102-no-hp", file="wp/app/creation_lines.py", old='LEFT_OUT = ("buy_hp",)', new="LEFT_OUT = ()", suites=U, rule="A8: no HP at level 1"),
    dict(id="p102-seen-filter", file="wp/ui/ns_catalog.py", old='        source = self.sources_of.get(kind, "") if "source" in self.parts else ""', new='        source = "ranniag"',
         suites=G, rule="B1: no filter works whose button is not seen"),
    dict(id="p102-status-name", file="wp/app/status_names.py", old="    return head + DOT + name if spell(entry)", new="    return name if spell(entry)", suites=G,
         rule="B5: the status of a spell by its English name"),
    dict(id="p102-fold", file="wp/ui/ns_things_page.py", old="            hm.turned(self.tabs.win, FOLDED, tab, fold)", new="            pass", suites=T, rule="A13: a folded section is remembered"),
    dict(id="p102-two-brands", file="wp/app/org_data.py", old="    if len(orgs) > 1:\n        names = \", \".join", new="    if False:\n        names = \", \".join", suites=T,
         rule="A13: two brands = the warning, no bonus"),
]
