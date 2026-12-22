"""Break registry: package 79b: making an own thing (the view of a type), the catalog list, icons, copying rolls, the
iteration of attacks."""
PA = ("ui/test_p79ba.py",)
AV, AKD, CR = "wp/model/attack_view.py", "wp/model/attack_kind.py", "wp/app/create.py"
TC, AC = "wp/commands/catalog_take_cmds.py", "wp/commands/active_cmds.py"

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
]
