"""Breaks of package 87D."""
PW = ["model/test_p87d_weapons.py"]
PR = ["ui/test_p87d_rules.py"]

ENTRIES = [
    dict(id="p87d-level", file="wp/model/weapon_props.py", old="if have < line.level or", new="if have + 1 < line.level or", suites=PR,
         rule="a property of a weapon comes at its level, not one below"),
    dict(id="p87d-shield", file="wp/model/weapon_props.py", old="if line.props.get(IF_SHIELD) and not _shield(ch):", new="if False:", suites=PR,
         rule="a spear takes one hand only beside a shield"),
    dict(id="p87d-shot", file="wp/model/weapon_props.py", old="gone = {it.iid for it in ch.items if it.iid in iids and reload_cost(ch, it)}",
         new="gone = set()", suites=PR, rule="an attack empties a crossbow"),
    dict(id="p87d-both", file="wp/model/weapon_props.py", old="    both = any(", new="    both = False and any(", suites=PR,
         rule="one press loads two hand crossbows from Specialist 2"),
    dict(id="p87d-bow", file="wp/model/weapon_props.py", old='dv.ability_mod(ch, "str") < item.str_rating', new='dv.ability_mod(ch, "str") <= item.str_rating',
         suites=PR, rule="-2 only below the strength of the bow"),
    dict(id="p87d-count", file="wp/model/special.py", old="return int(row[min(max(0, ch.iterative_count), len(row) - 1)])", new="return int(row[0])",
         suites=PR, rule="Momentum: the damage grows with the attacks of the round"),
    dict(id="p87d-dice", file="wp/model/special.py", old='    return "%dd%d%s" % (d.count * n,', new='    return "%dd%d%s" % (d.count,', suites=PR,
         rule="Crushing doubles the dice"),
    dict(id="p87d-stance", file="wp/model/stance_view.py", old="def stance_need(ch, ", new="def stance_need(ch, f):\n    return \"\"\n\n\ndef _old_need(ch, ",
         suites=PW + PR, rule="a stance of a group has its level and its weapon"),
    dict(id="p87d-after", file="wp/commands/weapon_cmds.py", old="    if back > 0:", new="    if False:", suites=PR, rule="killed: an action back"),
    dict(id="p87d-done", file="wp/app/strike_after.py", old='not a.pays and (where, a.aid) in done', new='False', suites=PR, rule="a button once an attack"),
    dict(id="p87d-words", file="wp/app/strikes.py", old="said=tuple(", new="said=() and tuple(", suites=PR, rule="nonlethal is said beside the damage"),
]
