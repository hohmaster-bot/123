"""Break registry: package 44 (P2 the base buff flag and the status refresh on reuse; P3 the status damage dice;
P4 the skill family sub-skill)."""
M2 = ("model/test_pkg44a.py",)
RAN_AB = "wp/catalog/data/race_abilities/ranniag.json"
CC = "wp/commands/combat_cmds.py"
M3 = ("model/test_pkg44b.py",)
TK = "wp/core/tick.py"
DC = "wp/core/dice.py"
UI4 = ("ui/test_p44d.py",)

ENTRIES = [
    # ------------------------------------------------------------ P2 decision 3: base buffs (Q117)
    dict(id="p44-base-all", file="wp/model/sheet_numbers.py", old='    return [it for it in at_base(ch) if itm.immaterial(it) and not tower.off(ch, it)]',
         new='    return at_base(ch)', suites=M2,
         rule="decision 3: only a base buff gives its bonuses at the base (a longsword at the base gives nothing)"),
    dict(id="p44-base-none", file="wp/model/item_view.py", old="+ dv.base_buffs(ch):", new="+ []:", suites=M2,
         rule="decision 3: a base buff at the base gives its acting tab (Strong +2 Str)"),
    dict(id="p44-base-convert", file='wp/catalog/item_fields.py',
         old='"pouch", "source")',
         new='"pouch", "source", "base_buff")', suites=M2,
         rule="decision 3: the catalog flag base_buff reaches the item"),
    dict(id="p44-base-sample", file="wp/catalog/convert.py", old='        fields["carried"] = False\n',
         new='        fields["carried"] = True\n', suites=M2,
         rule="decision 3 / package 45 Q330: the example Strong is a base buff lying at the base (retargeted in package "
              "45: Strong left the items catalog)"),
    # ------------------------------------------------------------ P2 decision 2: refresh on reuse (Q286)
    dict(id="p44-refresh-off", file=CC, old="    if st.active and st.refresh_on_reuse:\n",
         new="    if False:\n", suites=M2, rule="decision 2: used again while active refreshes (not refused)"),
    dict(id="p44-refresh-duration", file=CC, old="    again = ef.activate(replace(st, active=False), ticks)\n",
         new="    again = st\n", suites=M2, rule="decision 2: the refresh sets the duration back to 2"),
    dict(id="p44-refresh-stack", file=CC,
         old="        again = replace(again, temp_hp_left=again.temp_hp_left + max(0, gained))\n",
         new="        again = replace(again, temp_hp_left=again.temp_hp_left + 2)\n", suites=M2,
         rule="decision 2: a second use while active does not stack the temp HP (up to 2, not 4)"),
    dict(id="p44-refresh-field", file="wp/model/races.py", old='"temp_hp_stacks",\n                 "refresh_on_reuse", "per_tick_dice",',
         new='"temp_hp_stacks", "per_tick_dice",', suites=M2, rule="decision 2: the race data flag refresh_on_reuse reaches the status"),
    dict(id="p44-swing-ticks", file=RAN_AB, old='"full_ticks": 2,\n     "refresh_on_reuse": true,\n     "one_shot"',
         new='"full_ticks": 1,\n     "refresh_on_reuse": true,\n     "one_shot"', suites=M2,
         rule="decision 2: Heavy swing lasts 2 zero-initiative ticks"),
    dict(id="p44-tail-ticks", file=RAN_AB, old='"full_ticks": 2,\n     "refresh_on_reuse": true,\n     "effects"',
         new='"full_ticks": 1,\n     "refresh_on_reuse": true,\n     "effects"', suites=M2,
         rule="decision 2: Dragon tail lasts 2 zero-initiative ticks"),
    # ------------------------------------------------------------ P3 decision 4: status damage dice
    dict(id="p44-dice-ignored", file=TK, old="        amount = max(0, -ef.tick_hp(s)) + (rolled[i].total if i in rolled else 0)\n",
         new="        amount = max(0, -ef.tick_hp(s))\n", suites=M3, rule="decision 4: the rolled dice damage is applied at the tick"),
    dict(id="p44-dice-bonus", file=DC, old="max(0, sum(dice) + d.bonus)", new="max(0, sum(dice))", suites=M3,
         rule="decision 4: 2d6+1 rolling 2 and 5 -> 8 (the +1 counts)"),
    dict(id="p44-dice-sign", file=DC, old='* (-1 if m.group("sign") == "-" else 1)', new="", suites=M3,
         rule="decision 4: 3d8-2 has the bonus -2"),
    dict(id="p44-dice-source", file=DC, old="int(_SOURCE[0].randint(1, d.size))", new="int(random.randint(1, d.size))",
         suites=M3, rule="decision 4: every roll goes through the ONE injectable random source"),
    dict(id="p44-dice-validate", file="wp/commands/edit_cmds.py", old="    if str(text or \"\").strip() and not dice.valid(text):\n",
         new="    if False:\n", suites=M3, rule="decision 4: a bad dice text is refused with a message"),
    dict(id="p44-dice-journal", file="wp/commands/combat_cmds.py", old='{"report": rep, "dice": rep.rolls, "summons_ended": ended}',
         new='{"report": rep, "summons_ended": ended}', suites=M3, rule="decision 4: the roll and the result go to the journal"),
    dict(id="p44-dice-schema", file="wp/catalog/data/catalog_schemas.json", old='{"name": "per_tick_dice", "type": "dice"}',
         new='{"name": "per_tick_dice", "type": "str"}', suites=M3, rule="decision 4: the statuses catalog checks the dice text"),
    dict(id="p44-dice-view", file="wp/model/container_view.py", old="note=s.note, per_tick_dice=ef.tick_dice(s), stacks",
         new="note=s.note, stacks", suites=M3, rule="decision 4: the status view gives the dice text (hover)"),
    dict(id="p44-dice-hover", file="wp/app/status_list.py",
         old="        if e.per_tick_dice:", new="        if False:",
         suites=("ui/test_p44c.py",), rule="decision 4: the status hover shows the dice text"),
    # ------------------------------------------------------------ P4 decision 5: the skill family sub-skill
    dict(id="p44-sub-ask", file="wp/ui/tab_catalogs.py",
         old="            if ui_data.needs_sub(self.session, row.kind, row.id):", new="            if False:",
         suites=UI4, rule="decision 5: Add / Buy of a skill family asks the sub-skill name"),
    dict(id="p44-sub-probe", file="wp/app/ui_data.py", old="            p = dict(p, sub=SUB_PROBE)\n",
         new="            pass\n", suites=UI4, rule="decision 5: a family is not greyed (the name is asked on the click)"),
    dict(id="p44-sub-family-only", file="wp/app/ui_data.py", old='    return bool(e and e.get("param"))\n',
         new="    return bool(e)\n", suites=UI4, rule="decision 5: only a skill family asks the name"),
]
