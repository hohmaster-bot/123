"""Break registry: package 73 (RULES/resources.md "A hit from parts", RULES/buffs.md "One-time changes", RULES/weapons.md
"Damage parts"): the hit command and its window, the one-time changes of any value, the parts of the weapon damage."""
A, U = ("model/test_pkg73a.py",), ("ui/test_p73.py",)
HP, HC, DW, HD = "wp/model/hit_parts.py", "wp/commands/hit_cmds.py", "wp/ui/damage_window.py", "wp/app/hit_data.py"

ENTRIES = [
    # ------------------------------------------------------------ A: the hit from parts
    dict(id="p73-balance-extra", file="wp/core/damage.py", old="    need = to_hp + max(0, int(balance_extra))", new="    need = to_hp",
         suites=A + U, rule="L1: the stat rows take the balance of the same hit"),
    dict(id="p73-drain-kind", file=HC, old="        if r.row.kind == hp.DRAIN:", new="        if False:", suites=A + U,
         rule="a drain row raises the drain, not the damage"),
    dict(id="p73-other", file=HP, old="    return sum(per.get(r.row.kind, 0) * r.after", new="    return sum(per.get(r.row.kind, 2) * r.after",
         suites=A, rule="Q505: 'other' takes no balance"),
    dict(id="p73-bigger", file="wp/model/defense_view.py", old="    key, value = max(found, key=lambda x: x[1], default=(\"\", 0))",
         new="    key, value = min(found, key=lambda x: x[1], default=(\"\", 0))", suites=A + U, rule="L1: the BIGGER of DR and the resistances"),
    dict(id="p73-dr-physical", file="wp/model/defense_view.py",
         old="if DR not in skip and any(t in PHYSICAL for t in types) else []", new="if DR not in skip else []", suites=A,
         rule="DR works only with a physical type among the tags"),
    dict(id="p73-skip", file=HC, old="hp.reduced(ch, parsed, tuple(skip), given)", new="hp.reduced(ch, parsed, (), given)",
         suites=A + U, rule="the gear: a skipped reduction does not work in this hit"),
    dict(id="p73-absorb-types", file="wp/core/damage.py", old="not any(t in ab.dtypes for t in types)", new="types[:1] != ab.dtypes[:1]",
         suites=A, rule="a typed absorber takes a row with one fitting type of several"),
    dict(id="p73-cap", file=HC, old="    if ch.in_combat and rep.hp_loss > 0:", new="    if ch.in_combat:", suites=A,
         rule="Q450: stat damage alone does not lower the balance cap"),
    dict(id="p73-two-stats", file=HP, old="            if stat:\n", new="            if False:\n", suites=A, rule="one stat in a row"),
    dict(id="p73-one-hit", file=DW, old="                self.apply()\n            event.accept()",
         new="                pass\n            event.accept()", suites=U, rule="10.3: Enter = one hit"),
    dict(id="p73-stays-open", file=DW, old="        self.clear()\n        return r", new="        self.accept()\n        return r",
         suites=U, rule="10.3: the window stays open and empty for the next hit"),
    dict(id="p73-ctrl-enter", file=DW, old="            if event.modifiers() & Qt.ControlModifier:", new="            if False:",
         suites=U, rule="10.3: Ctrl+Enter = the complex form"),
    dict(id="p73-preview", file=DW, old="[t for _id, t in o.totals]", new="[]", suites=U, rule="10.3: the result is shown before the hit"),
    dict(id="p73-gear-once", file=DW, old="        self.skip = set()                      # a", new="        pass                      # a", suites=U,
         rule="a skipped reduction is the choice of one hit"),
    dict(id="p73-gear-relevant", file=HP, old="for t in types if dfv.resist(ch, t)]", new="for t in dfv.TYPES if dfv.resist(ch, t)]",
         suites=U, rule="the gear offers only what fits the types of the rows"),
    dict(id="p73-kind-alone", file=HD, old="        if kinds and not stats:", new="        if False:", suites=U,
         rule="a kind needs a stat"),
    dict(id="p73-journal", file="wp/app/journal_text.py", old='    if cmd == "take_hit":', new="    if False:", suites=("model/test_pkg73a.py", "ui/test_p62.py"),
         rule="the journal names the parts of the hit"),
]
