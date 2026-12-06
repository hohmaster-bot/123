"""Break registry: package 45 (P1 the owner answers Q330 / Q105 / Q309; P2-P5 the magic classes catalog)."""
M1 = ("model/test_pkg45a.py",)
PC = "wp/commands/progression_cmds.py"

ENTRIES = [
    # ------------------------------------------------------------ P1 Q330: a base buff is not equipment
    dict(id="p45-q330-equip", file="wp/commands/item_cmds.py", old="    if it.base_buff:\n", new="    if False:\n",
         suites=M1, rule="Q330: a base buff is never worn or held"),
    dict(id="p45-q330-base", file="wp/catalog/convert.py", old='        fields["carried"] = False\n',
         new='        fields["carried"] = True\n', suites=M1, rule="Q330: a base buff taken from a catalog lies at the base"),
    # ------------------------------------------------------------ P1 Q105: professionalism at most <level> times
    dict(id="p45-q105-limit", file=PC, old="    if ch.professionalism + 1 > ch.level:\n",
         new="    if ch.professionalism + 1 > ch.level + 1:\n", suites=M1,
         rule="Q105: professionalism at most <character level> times"),
    dict(id="p45-q105-once", file=PC, old="    if ch.professionalism + 1 > ch.level:\n",
         new="    if ch.professionalism >= 1:\n", suites=M1, rule="Q105: level 3 buys it 3 times (not once)"),
    dict(id="p45-q105-count", file=PC, old="    new = replace(ch, skills=new_skills, professionalism=ch.professionalism + 1,\n",
         new="    new = replace(ch, skills=new_skills, professionalism=1,\n", suites=M1,
         rule="Q105: every purchase adds 1 to the count"),
    dict(id="p45-q105-own", file=PC, old="        new = replace(ch, professionalism=ch.professionalism + 1, training=_pay(ch, tr.PROFESSIONALISM_COST, source))\n",
         new="        new = replace(ch, professionalism=ch.professionalism + 1)\n", suites=M1,
         rule="Q105 / Q333: the own class professionalism costs the 300 too"),
    # ------------------------------------------------------------ P1 Q309: race packs hold the priced traits
    dict(id="p45-q309-rahim", file="wp/catalog/data/packs/ranniag.json",
         old=',\n    "race_abilities:dragon_flight",\n    "race_abilities:dragon_good_flight"\n', new='\n',
         suites=M1 + ("model/test_pkg40c.py",), rule="Q309: the Rahim pack holds Flight and Good flight"),
]
