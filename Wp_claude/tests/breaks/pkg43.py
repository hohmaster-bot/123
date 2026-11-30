"""Break registry: package 43 (P2 the mechanisms reference links and template; P3 one reader of the weapon
qualification levels; P4 the qualification abilities)."""
DL = ("storage/test_doc_links.py",)
REF = "Wp_claude/ARCH/mechanisms.md"
M3 = ("model/test_pkg43c.py",)
WC = "wp/catalog/weapons_catalog.py"

ENTRIES = [
    # ------------------------------------------------------------ P2 the reference: links resolve, one template
    dict(id="p43-doc-anchor", file=REF, old="## Rerolls\n", new="## Reroll charges\n", suites=DL,
         rule="D43: a link to mechanisms.md#rerolls (RULES/buffs.md) must resolve"),
    dict(id="p43-doc-template", file=REF, old="- Limits: none known.\n\n## Rerolls", new="\n## Rerolls", suites=DL,
         rule="owner decision 1: every mechanism in the same template"),
    # ------------------------------------------------------------ P3 one reader of the qualification levels
    dict(id="p43-levels-user", file=WC,
         old='    levels.update(dict(layers.user.meta if layers.user is not None else {}).get("qualification_levels", {}))\n',
         new="", suites=M3, rule="Q135: the user file's qualification levels count on top of the shipped table"),
    dict(id="p43-levels-take", file="wp/commands/catalog_take_cmds.py",
         old='    return wcat.qualification_levels(cs.Layers(cs.load_shipped("weapons"), None))\n',
         new="    return {}\n", suites=M3, rule="catalog_add reads the same qualification table"),
]
