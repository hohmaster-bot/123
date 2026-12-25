"""Break registry: package 89B (the class Mekhanik: modes paid in rounds, options by points, machines, professionalism)."""
M = ("model/test_p89b_mekhanik.py",)
U = ("ui/test_p89b_ui.py",)

ENTRIES = [
    dict(id="p89b-pay-late", file="wp/core/effects.py", old="    if status.pay_every and rounds_to_pay(status) > 1:", new="    if False:",
         suites=M, rule="C3: the suit is paid after every five rounds, not every round"),
    dict(id="p89b-reminder", file="wp/model/summons.py", old="            if ef.rounds_to_pay(s) == 1:", new="            if False:",
         suites=M, rule="C3: a reminder one round before the payment"),
    dict(id="p89b-rebuild-free", file="wp/commands/press_cmds.py", old="replace(s, tags=s.tags + (USED,)) if", new="s if",
         suites=M, rule="C3: after the first start dropping an upgrade costs time points"),
    dict(id="p89b-alpha-suit", file="wp/model/creature_gear.py", old="    return mode_effects(ch, cr.shares) if cr.shares and cr.active else ()", new="    return ()",
         suites=M, rule="D1: Alpha has the upgrades always, without fuel"),
    dict(id="p89b-alpha-gone", file="wp/commands/creature_cmds.py", old="    if cl.live(ch, cr).keeps:                  # it is switched off", new="    if False:  # it is switched off",
         suites=M, rule="D1: a card that keeps itself is not deleted"),
    dict(id="p89b-burst", file="wp/model/summons.py", old="a.bursts or a.spends and n is None and bool(a.damage)", new="a.bursts",
         suites=U, rule="D6: a drone that worked is used up"),
    dict(id="p89b-ruin", file="wp/commands/pool_action_cmds.py", old="        if act.empties and", new="        if False and",
         suites=M, rule="C2: the destroyed storage is empty"),
    dict(id="p89b-craft", file="wp/model/derived_view.py", old="    return tuple(b for b in all_bonuses(ch) if b.target == CRAFT_TRAINED)", new="    return ()",
         suites=M, rule="C2: + professionalisms on the trained crafts"),
    dict(id="p89b-factory-two", file="wp/commands/option_cmds.py", old="    ch = _former(ch)\n", new="",
         suites=M, rule="C2: the next choice of the factory takes the former away"),
    dict(id="p89b-press-owner", file="wp/commands/creature_cmds.py", old="    ch, cr, info = _pay(ch, cr, prc.actions_of(ch, a, asked), info)", new="    pass",
         suites=U, rule="D1: a button of the suit takes the actions of Alpha"),
]
