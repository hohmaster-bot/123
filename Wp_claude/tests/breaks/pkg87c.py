"""Breaks of package 87C."""
PR = ["model/test_p87c_rules.py"]
PT = ["model/test_p87c_templates.py"]
PG = ["model/test_p87c_size.py"]

ENTRIES = [
    dict(id="p87c-instead", file="wp/app/module_view.py", old='return frozenset(e["instead_of"] for e in rows if e.get("instead_of") and e.get("module") == mid)',
         new="return frozenset()", suites=PR, rule="a base entry is not seen beside its replacement"),
    dict(id="p87c-gift-limit", file="wp/model/group_gift.py", old="got = min(got, int(upto))", new="got = got", suites=PT,
         rule="a gift of a group never goes above its limit"),
    dict(id="p87c-gift-more", file="wp/model/group_gift.py", old="else level + int(MORE)", new="else level", suites=PT,
         rule="a group that has the level gets two steps more"),
    dict(id="p87c-cha-limit", file="wp/model/derived_view.py", old="return stg.limited(ch, name, ch.ability(name).current + stg.stat_bonus(ch, name))",
         new="return ch.ability(name).current + stg.stat_bonus(ch, name)", suites=PT, rule="everything reads the limited score"),
    dict(id="p87c-thirst", file="wp/commands/gear_cmds.py", old="if any(s.sid == mark and s.active for s in ch.statuses):", new="if False:",
         suites=PT, rule="no thirst after a cycle with blood"),
    dict(id="p87c-asleep", file="wp/commands/active_cmds.py", old="if stv.sleeps(ch, f):", new="if False:", suites=PT,
         rule="a sleeping ability is not pressed"),
    dict(id="p87c-counter", file="wp/model/asleep.py", old="    return replace(after, asleep=Asleep(places=places, **kept))", new="    return after",
         suites=PR, rule="a counter survives the switch of the rule set"),
    dict(id="p87c-hymn", file="wp/commands/action_cmds.py", old="n = stg.value(ch, ROUND) if ch.in_combat else 0", new="n = 0", suites=PT,
         rule="the hymn takes an action of every new round"),
    dict(id="p87c-back", file="wp/commands/hit_cmds.py", old="HALF = rd.ref(\"effect.half_divisor\")", new="HALF = 1", suites=PT,
         rule="half of a damage"),
    dict(id="p87c-injury", file="wp/core/injuries.py", old="if injury.ignored or not injury.halved:", new="if not injury.halved:", suites=PT,
         rule="an ignored injury does nothing"),
    dict(id="p87c-shield", file="wp/commands/attack_cmds.py", old="        ch = shield_drop.after(ch, record)", new="        pass", suites=PT,
         rule="no shield bonus after a blow with the shield"),
    dict(id="p87c-price", file="wp/app/template_data.py", old="def experience(session):", new="def experience(session):\n    return 0\n\n\ndef _old(session):",
         suites=PT, rule="a tier costs experience"),
]
ENTRIES.append(dict(id="p87c-large-twice", file="wp/model/size_view.py", old="    return max([cdv.LADDER.index(ch.size)] + [place for _src, place in _said(ch, True)])",
                    new="    return cdv.LADDER.index(ch.size) + sum(place - 2 for _src, place in _said(ch, True))", suites=["model/test_p96r_size.py"], rule="Large of the race and of a template count once"))
