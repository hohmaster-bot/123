"""Break registry: package 77 (the final check): natural attacks configured like a weapon attack (RULES/combat.md "Natural
attacks"), then the bugs found by the check."""
N, NU = ("model/test_pkg77a.py",), ("ui/test_p77a.py",)
B, BU = ("model/test_pkg77b.py",), ("ui/test_p77b.py",)
NM, FT, FJ = "wp/model/natural.py", "wp/app/form_tables.py", "wp/app/data/forms.json"

ENTRIES = [
    # ------------------------------------------------------------ part 0: natural attacks
    dict(id="p77-natural-damage-stat", file=NM, old="damage_stat=a.damage_stat or None", new="damage_stat=None", suites=N + NU,
         rule="0: any stat (or none) to damage"),
    dict(id="p77-natural-mult", file=NM, old="else a.damage_mult\n", new="else 1\n", suites=N + NU, rule="0: any multiplier of it"),
    dict(id="p77-natural-kind", file=NM, old="kind = a.attack_kind or MELEE", new="kind = MELEE", suites=N,
         rule="0: melee / ranged / thrown"),
    dict(id="p77-natural-step", file=NM, old="iterative_step=a.iterative_step", new="iterative_step=None", suites=N,
         rule="0: its own series penalty"),
    dict(id="p77-natural-reactions", file=NM, old="cost_reactions=a.cost_reactions", new="cost_reactions=0", suites=N,
         rule="0: the reactions it spends"),
    dict(id="p77-natural-keen", file=NM, old="keen=a.keen", new="keen=False", suites=N, rule="0: keen"),
    dict(id="p77-natural-finesse", file=NM, old="finesse=a.finesse", new="finesse=False", suites=N, rule="0: finesse"),
    dict(id="p77-row-defaults", file=FT, old="            v = known.get(c.key)\n", new="            v = 0\n", suites=N,
         rule="0: a new row starts with the defaults of its record"),
    dict(id="p77-row-zero", file=FT, old="(v != known[k] if k in known else v not in", new="(v not in", suites=N,
         rule="0: a factor 0 of a catalog entry is written"),
    dict(id="p77-number-limits", file="wp/app/forms.py", old='            raise FormError("form.out_of_range", (name, raw.strip(), field.low, field.high))\n',
         new="            pass\n", suites=N, rule="0: the limits of a number with a fraction"),
    dict(id="p77-weapon-form", file=FJ, old='"stat", "damage_stat", "damage_mult", "primary"', new='"stat", "primary"', suites=N + NU,
         rule="0: the same settings of a weapon attack are in its form"),
    dict(id="p77-attack-cost", file="wp/ui/attack_list.py", old='            tip += NL + tr(key, n=n) if n else ""\n', new="            pass\n",
         suites=NU, rule="0: the price of an attack is in its hover"),
    # ------------------------------------------------------------ B, C: the bugs the check found
    dict(id="p77-first-die", file="wp/commands/class_cmds.py", old="    if old == die or not ch.hp_rolls or ch.hp_rolls[0] != old:\n",
         new="    if True:\n", suites=B, rule="B: level 1 = the maximum of the die of the class"),
    dict(id="p77-weapon-attack", file="wp/model/records.py",
         old="    out += [r for r in (default_record(ch, it) for it in ch.items if it.iid in held) if r is not None]\n", new="", suites=B + BU,
         rule="B: a weapon in the hands has an attack"),
    dict(id="p77-weapon-two-hands", file="wp/model/records.py", old='grip="two" if it.hands == TWO_HANDED else "one")', new='grip="one")', suites=B,
         rule="B: a two-handed weapon is held with two hands"),
    dict(id="p77-form-words", file="wp/app/form_words.py", old='    for family in ["choice." + key] + forms.DEF["words"].get(key, []):\n',
         new="    for family in []:\n", suites=B + BU, rule="B: no list of a form shows an id"),
    dict(id="p77-class-group", file=FJ, old='"plain": ["class_abilities.group"]', new='"plain": []', suites=B,
         rule="B: the choice group of an own class ability is typed"),
    dict(id="p77-effect-carrier", file="wp/ui/effect_dialog.py", old="self.carrier.setCurrentIndex(here[0])", new="pass", suites=BU,
         rule="B: the effect goes to the ability it was opened for"),
    dict(id="p77-effect-targets", file="wp/ui/effect_dialog.py", old='        self._filter("")                   #', new="        #", suites=BU,
         rule="B: the targets are in the list before a search"),
    dict(id="p77-pick-row", file="wp/ui/tab_pages.py", old='self.block.message.setText(self._tr("tabs_page.pick_row"))', new="pass", suites=BU,
         rule="B: a button without a picked row says so"),
    dict(id="p77-altgr", file="wp/ui/overlay_win.py", old='    return " ".join(signs)\n', new='    return ""\n', suites=B,
         rule="C: Ctrl+Alt is AltGr: the signs it takes away"),
    dict(id="p77-altgr-warn", file="wp/ui/key_edit.py", old="            if signs:\n", new="            if False:\n", suites=BU,
         rule="C: the warning of the table of the keys"),
    dict(id="p77-wide-font", file="Wp_claude/tools/ds_inner.py", old="        cw = wide[col]\n", new="        cw = room // 3\n",
         suites=("ui/test_p65b.py",), rule="C: the words of the AC cells do not depend on the font"),
]
