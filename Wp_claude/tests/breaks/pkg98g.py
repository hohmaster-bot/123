"""Queue task 65: the breaks of the feats that count."""
F, U = ("model/test_p98g_feats.py",), ("ui/test_p98g_ui.py",)
M = "wp/model/feat_marks.py"
ENTRIES = [
    dict(id="p98g-more", file="wp/model/twf.py", old="    return 0 if ch.iterative_count else fm.off_strikes(ch)", new="    return fm.off_strikes(ch)", suites=F,
         rule="the further strikes of the other hand once a round"),
    dict(id="p98g-more-pen", file="wp/model/twf.py", old="strike(replace(ch, iterative_count=n))", new="strike(ch)", suites=F, rule="[OWNER] the second and third strike at -5, -10"),
    dict(id="p98g-str", file="wp/model/attack_view.py", old="record.grip == OFF and has_flag(ch, fm.OFF_STR)", new="False", suites=F, rule="[OWNER] Double Slice: the whole Str"),
    dict(id="p98g-second", file="wp/app/attack_rows.py", old="dict(attack_row(ch, w.second, m.mid), grip=LIGHT,", new="dict(attack_row(ch, w.second, m.mid),", suites=F,
         rule="Power Attack: the second weapon of a paired technique is the other hand"),
    dict(id="p98g-focus", file="wp/model/item_view.py", old="return v + fm.shield_focus(ch, it) if v > 0 else v", new="return v", suites=F, rule="[OWNER] any shield gives +1 more"),
    dict(id="p98g-bash", file="wp/commands/shield_drop.py", old=" or has_flag(ch, fm.BASH)", new="", suites=F, rule="[OWNER] Improved Shield Bash keeps the AC"),
    dict(id="p98g-cmd", file=M, old="base = iv.shield_base(it, dv.picks(ch, it))", new="base = iv.shield_value(it, dv.picks(ch, it))", suites=F,
         rule="[OWNER] the CMD has the base and the focus, not the enchantment"),
    dict(id="p98g-buckler", file=M, old="return BUCKLER if any(w in name", new="return it.shield_type if any(w in name", suites=F, rule="[OWNER] buckler / light / heavy / tower"),
    dict(id="p98g-dice", file="wp/model/special.py", old="dp.Part(times(die, n), 0,", new="dp.Part(die, 0,", suites=F, rule="[OWNER] Fatal Strike II, III: twice, three times"),
    dict(id="p98g-dice-size", file="wp/model/special.py", old="die = size_view.die(ch, *a.dice, die_kind(ch, record, item)) if any(a.dice) else \"\"", new="die = a.dice[1]", suites=F,
         rule="the base dice follow the size"),
    dict(id="p98g-dice-flat", file="wp/model/special.py", old="n * stg.value(ch, fm.DICE_DAMAGE)", new="stg.value(ch, fm.DICE_DAMAGE)", suites=F, rule="[OWNER] +2 for each time"),
    dict(id="p98g-confirm", file="wp/app/roll_text.py", old="    return crit_hint(row) + sum(", new="    return crit_hint(row) + 0 * sum(", suites=F, rule="[OWNER] Critical Focus +4 to the confirmation"),
    dict(id="p98g-double", file="wp/model/attack_view.py", old=" or fm.crit_doubled(ch, record.group)", new="", suites=F, rule="[OWNER] Improved Critical doubles the range"),
    dict(id="p98g-heal", file=M, old="return n + max(0, _value(ch, HEAL)) if n > 0 else n", new="return n", suites=F, rule="[OWNER] half of Con more, at least 1"),
    dict(id="p98g-tough", file=M, old="replace(ch.traits, diehard=True, auto_stabilize=True) if has_flag(ch, DIEHARD) else ch.traits", new="ch.traits", suites=F, rule="[OWNER] Diehard is stable by itself"),
    dict(id="p98g-lance", file="wp/model/strike.py", old="strike=dict(st.strike, triple=True)", new="strike=dict(st.strike)", suites=F, rule="[OWNER] triple damage with a lance"),
    dict(id="p98g-swift", file="wp/commands/combat_cmds.py", old="if turn and ch.in_combat else ch", new="if False else ch", suites=F, rule="[OWNER] Deadly Aim: a swift action"),
    dict(id="p98g-ask", file="wp/ui/ns_feats.py", old="if new.choice_kind and self.block.win is not None", new="if False", suites=U, rule="the group is chosen at the taking"),
    dict(id="p98g-lines", file="wp/app/attack_rows.py", old="        out.append(r)\n    return out\n", new="        return [r]\n    return out\n", suites=U, rule="every strike of the other hand has its line"),
    dict(id="p98g-source", file="wp/model/sources.py", old="            rows += focus\n", new="", suites=U, rule="the hover names the feat as the source"),
]
