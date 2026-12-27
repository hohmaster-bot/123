"""Break registry: package 89A (creatures: their own actions, row, statuses; the windows, the cells, the gift)."""
P = ("model/test_p89a_play.py",)
U = ("ui/test_p89a_ui.py",)

ENTRIES = [
    dict(id="p89a-row-free", file="wp/model/summons.py", old="    return itv.factor(cr.attacks_made, ch) * min(0, int(ch.rules_settings.iterative_step))",
         new="    return 0", suites=P, rule="A4: a creature has its own row of attacks"),
    dict(id="p89a-actions-stay", file="wp/commands/creature_cmds.py", old="    return replace(cr, actions_used=0, reactions_used=0, attacks_made=0, throws_made=0)",
         new="    return cr", suites=P, rule="A4: the zero initiative gives the actions and the row back"),
    dict(id="p89a-status-still", file="wp/commands/creature_cmds.py", old="            cr = through(ch, cr, \"tick\")[0]\n",
         new="            pass\n", suites=P, rule="A4: a status on a creature lives its rounds"),
    dict(id="p89a-charges-refill", file="wp/model/creature_live.py", old="replace(out, feats=_charges(out.feats, cr.feats))", new="out",
         suites=P, rule="A1: a card that follows its ability keeps its charges"),
    dict(id="p89a-down-unknown", file="wp/model/summons.py", old="cr.hp_current <= 0 and hp_max(ch, cr) > 0", new="cr.hp_current <= 0",
         suites=U, rule="A9: a card without a number of HP is no wounded one"),
    dict(id="p89a-two-familiars", file="wp/commands/summon_cmds.py", old="    if same is not None and src.tier == stt.COMPANION:", new="    if False:",
         suites=U, rule="A9: a companion of an ability is one"),
    dict(id="p89a-page-stays", file="wp/ui/creature_windows.py", old="            self.done(0)\n", new="            pass\n",
         suites=U, rule="A8: the window of a removed creature goes"),
    dict(id="p89a-cell-gone", file="wp/app/creature_cells.py", old="    if b is None or what not in WHATS:\n        return None\n", new="    if b is None:\n        return qc.State(\"x\")\n",
         suites=U, rule="A6: a cell of a removed creature is empty"),
]
