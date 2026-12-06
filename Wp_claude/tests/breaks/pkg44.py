"""Break registry: package 44 (P2 the base buff flag and the status refresh on reuse; P3 the status damage dice;
P4 the skill family sub-skill)."""
M2 = ("model/test_pkg44a.py",)
RAN_AB = "wp/catalog/data/race_abilities/ranniag.json"
CC = "wp/commands/combat_cmds.py"

ENTRIES = [
    # ------------------------------------------------------------ P2 decision 3: base buffs (Q117)
    dict(id="p44-base-all", file="wp/model/sheet_numbers.py", old="    return [it for it in at_base(ch) if it.base_buff]\n",
         new="    return at_base(ch)\n", suites=M2,
         rule="decision 3: only a base buff gives its bonuses at the base (a longsword at the base gives nothing)"),
    dict(id="p44-base-none", file="wp/model/item_view.py", old="+ dv.base_buffs(ch):", new="+ []:", suites=M2,
         rule="decision 3: a base buff at the base gives its acting tab (Strong +2 Str)"),
    dict(id="p44-base-convert", file="wp/catalog/convert.py", old=', "ilvl", "base_buff")', new=', "ilvl")', suites=M2,
         rule="decision 3: the catalog flag base_buff reaches the item"),
    dict(id="p44-base-sample", file="wp/catalog/data/items.json", old='"base_buff": true', new='"base_buff": false',
         suites=M2, rule="decision 3: the shipped sample Strong is a base buff"),
    # ------------------------------------------------------------ P2 decision 2: refresh on reuse (Q286)
    dict(id="p44-refresh-off", file=CC, old="    if st.active and st.refresh_on_reuse:\n",
         new="    if False:\n", suites=M2, rule="decision 2: used again while active refreshes (not refused)"),
    dict(id="p44-refresh-duration", file=CC, old="    again = ef.activate(replace(st, active=False), ticks)\n",
         new="    again = st\n", suites=M2, rule="decision 2: the refresh sets the duration back to 2"),
    dict(id="p44-refresh-stack", file=CC,
         old="        again = replace(again, temp_hp_left=again.temp_hp_left + max(0, gained))\n",
         new="        again = replace(again, temp_hp_left=again.temp_hp_left + 2)\n", suites=M2,
         rule="decision 2: a second use while active does not stack the temp HP (up to 2, not 4)"),
    dict(id="p44-refresh-field", file="wp/model/races.py", old='"temp_hp_stacks",\n                 "refresh_on_reuse")',
         new='"temp_hp_stacks")', suites=M2, rule="decision 2: the race data flag refresh_on_reuse reaches the status"),
    dict(id="p44-swing-ticks", file=RAN_AB, old='"full_ticks": 2,\n     "refresh_on_reuse": true,\n     "one_shot"',
         new='"full_ticks": 1,\n     "refresh_on_reuse": true,\n     "one_shot"', suites=M2,
         rule="decision 2: Heavy swing lasts 2 zero-initiative ticks"),
    dict(id="p44-tail-ticks", file=RAN_AB, old='"full_ticks": 2,\n     "refresh_on_reuse": true,\n     "effects"',
         new='"full_ticks": 1,\n     "refresh_on_reuse": true,\n     "effects"', suites=M2,
         rule="decision 2: Dragon tail lasts 2 zero-initiative ticks"),
]
