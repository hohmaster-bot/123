"""Break registry: package 43 (P2 the mechanisms reference links and template; P3 one reader of the weapon
qualification levels; P4 the qualification abilities)."""
DL = ("storage/test_doc_links.py",)
REF = "Wp_claude/ARCH/mechanisms.md"
M3 = ("model/test_pkg43c.py",)
WC = "wp/catalog/weapons_catalog.py"
M4 = ("model/test_pkg43d.py",)
UI4 = ("ui/test_p43d.py",)
IT = "wp/model/items.py"

ENTRIES = [
    # ------------------------------------------------------------ P2 the reference: links resolve, one template
    dict(id="p43-doc-anchor", file=REF, old="## Rerolls\n", new="## Reroll charges\n", suites=DL,
         rule="D43: a link to mechanisms.md#rerolls (RULES/buffs.md) must resolve"),
    dict(id="p43-doc-template", file=REF, old="- Limits: transfer_pool_mana has no UI button yet (the command and its reminder exist).\n\n## Rerolls", new="\n## Rerolls", suites=DL,
         rule="owner decision 1: every mechanism in the same template"),
    # ------------------------------------------------------------ P3 one reader of the qualification levels
    dict(id="p43-levels-user", file=WC,
         old='    levels.update(dict(layers.user.meta if layers.user is not None else {}).get("qualification_levels", {}))\n',
         new="", suites=M3, rule="Q135: the user file's qualification levels count on top of the shipped table"),
    dict(id="p43-levels-take", file="wp/commands/catalog_take_cmds.py",
         old='    return wcat.qualification_levels(cs.Layers(cs.load_shipped("weapons"), None))\n',
         new="    return {}\n", suites=M3, rule="catalog_add reads the same qualification table"),
    # ------------------------------------------------------------ P4 qualification abilities (owner decision 3)
    dict(id="p43-qual-worn", file=IT, old="    return worn(it) and qualification_level(it) >= a.level\n",
         new="    return qualification_level(it) >= a.level\n", suites=M4,
         rule="decision 3: an ability acts only while the item is in a slot"),
    dict(id="p43-qual-text", file=IT,
         old="    return tuple((a.aid, a.text, ability_active(it, a), a.level) for a in it.qualification_abilities)\n",
         new="    return tuple((a.aid, a.text, True, a.level) for a in it.qualification_abilities if ability_active(it, a))\n",
         suites=M4, rule="decision 3: the text is ALWAYS shown, an ability not reached is marked inactive"),
    dict(id="p43-qual-step", file="wp/commands/training_cmds.py", old="    cost = tr.qualification_cost(goal - now)\n",
         new="    cost = tr.qualification_cost(goal)\n", suites=M4, rule="gear.md: 50 training per level (1 -> 2 costs 50)"),
    dict(id="p43-qual-top", file="wp/commands/training_cmds.py", old="    if goal > top:\n", new="    if False:\n",
         suites=M4, rule="no qualification above the item's top level"),
    dict(id="p43-qual-read", file="wp/storage/character_io.py",
         old='               "Item": {"hidden_properties": "qualification_abilities"}}\n', new="               }\n",
         suites=M4, rule="decision 3: an old file's hidden properties load as qualification abilities"),
    dict(id="p43-qual-hover", file="wp/ui/tab_pages2.py",
         old='            self.table.item(r, 0).setToolTip(tl.link_tooltip(links, "item:" + row[0], tr, danger, base))\n',
         new='            self.table.item(r, 0).setToolTip(tl.link_tooltip(links, "item:" + row[0], tr, danger))\n',
         suites=UI4, rule="decision 3: the qualification abilities are shown on the item"),
    dict(id="p43-qual-next", file="wp/ui/tab_training.py", old="iid=iid, to_level=level + 1)",
         new="iid=iid, to_level=0)", suites=UI4, rule="decision 3: the Training tab buys the next level (50)"),
]
