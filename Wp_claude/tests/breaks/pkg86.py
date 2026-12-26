"""Break registry: package 86 (throws into Roll20, the names of a rule set, the module filter, the one table of
training, the downtime, the wizard's tower)."""
R = ("app/test_p86_roll20.py",)

ENTRIES = [
    dict(id="p86-foreign-tab", file="wp/roll20/client.py",
         old="        return next((key for key, url in tabs if url.startswith(self.prefix)), None)",
         new="        return next((key for key, url in tabs), None)", suites=R,
         rule="R: a script is sent only to a tab of the game"),
    dict(id="p86-throw-twice", file="wp/roll20/client.py",
         old="            got = json.loads(link.evaluate(key, page.script(lines, self.prefix, self.page, look)))",
         new="            link.evaluate(key, page.script(lines, self.prefix, self.page, look))\n"
             "            got = json.loads(link.evaluate(key, page.script(lines, self.prefix, self.page, look)))",
         suites=R, rule="R: one press is one throw"),
    dict(id="p86-name-no-mark", file="wp/i18n/ru.json", old='"resource.balance": "{~Balance.nom}",',
         new='"resource.balance": "Balance",', suites=("ui/test_p86n.py",),
         rule="N: the word of the balance comes from the rule set"),
    dict(id="p86-purchase-lost", file="wp/ui/tab_training.py",
         old='"buy_attention_course", "buy_seed", "sprout_seed", CATALOG)))',
         new='"buy_attention_course", "sprout_seed", CATALOG)))', suites=("ui/test_p86t.py",),
         rule="T1: nothing that can be bought is lost from the table"),
    dict(id="p86-craft-burns", file="wp/commands/gear_cmds.py", old="    new = replace(ch, attention=ch.attention + gain, ov=0, ov_craft=0, bp_current=bp)",
         new="    new = replace(ch, attention=ch.attention + gain, ov=0, bp_current=bp)", suites=("ui/test_p86t.py",),
         rule="T: the craft time points burn with the cycle"),
    dict(id="p86-tower-away", file="wp/model/tower.py",
         old="    return is_bonus(it) and (it.mana_missing > 0 or not inside(ch))",
         new="    return is_bonus(it) and it.mana_missing > 0", suites=("ui/test_p86w.py",),
         rule="W: a bonus of the tower does nothing while the player is away"),
    dict(id="p86-tower-unfinished", file="wp/model/tower.py",
         old="    return is_bonus(it) and (it.mana_missing > 0 or not inside(ch))",
         new="    return is_bonus(it) and not inside(ch)", suites=("ui/test_p86w.py",),
         rule="W: a bonus acts only when its 25 mana are in"),
    dict(id="p86-tower-slots", file="wp/commands/tower_cmds.py", old="    if not force and used + cost > most:",
         new="    if False:", suites=("ui/test_p86w.py",), rule="W: a bonus goes only into free slots of the tower"),
    dict(id="p86-module-default", file="wp/app/module_view.py", old='return module == mid or module in COMMON and entry',
         new='return True or module in COMMON and entry', suites=("model/test_p86f.py",),
         rule="F4: a thing of another rule set is not shown by default"),
]
