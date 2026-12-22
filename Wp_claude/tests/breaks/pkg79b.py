"""Break registry: package 79b: making an own thing (the view of a type), the catalog list, icons, copying rolls, the
iteration of attacks."""
PA = ("ui/test_p79ba.py",)
PB = ("ui/test_p79bb.py",)
AV, AKD, CR = "wp/model/attack_view.py", "wp/model/attack_kind.py", "wp/app/create.py"
TC, AC = "wp/commands/catalog_take_cmds.py", "wp/commands/active_cmds.py"
GS, MV = "wp/model/group_sources.py", "wp/model/maneuver_view.py"
MA, BA = "wp/commands/maneuver_cmds.py", "wp/commands/base.py"

ENTRIES = [
    # ------------------------------------------------------------ A: making an own thing
    dict(id="p79b-card-hit", file=AV, old="        return item.attack_stat\n", new="        pass\n", suites=PA,
         rule="A2: the stat to hit on the weapon card"),
    dict(id="p79b-card-damage", file=AKD, old="        own_stat = item.damage_stat or None\n", new="        pass\n",
         suites=PA, rule="A2: the damage stat on the weapon card"),
    dict(id="p79b-default-group", file=CR, old="    for k, v in VIEWS[view].get(\"default\", {}).items():",
         new="    for k, v in ():", suites=PA, rule="A4: an own weapon without a group still has its attack"),
    dict(id="p79b-use-button", file=TC, old="    return usage, (ClassActive(\"use\", name, \"\", spend),)",
         new="    return usage, ()", suites=PA, rule="A1: an own ability spends what its form says"),
    dict(id="p79b-short", file=AC, old="        if have is None or have < n:", new="        if have is None:",
         suites=PA, rule="A1: not enough of the resource = refused"),
    # ------------------------------------------------------------ B: own styles and weapon groups
    dict(id="p79b-group-sync", file=BA, old="            state = gs.sync(before, state)", new="            pass", suites=PB,
         rule="B: the group on the sheet brings its maneuvers and stances"),
    dict(id="p79b-group-level", file=MV, old="mst.level(ch, m.required_group) < m.required_level", new="False", suites=PB,
         rule="B: a maneuver below its level is unavailable"),
    dict(id="p79b-group-own", file=MA, old="    if m.required_group:", new="    if False:", suites=PB,
         rule="B: what the group brings is edited and removed in the group"),
    dict(id="p79b-group-gone", file=GS, old="        elif k in want:", new="        else:\n            out.append(x)\n        if False:",
         suites=PB, rule="B: the group taken off = its maneuvers go"),
]
