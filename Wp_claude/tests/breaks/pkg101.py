"""Package 101 (queue task 82): the breaks of the faults found by hand and of the main screen."""
F = ("ui/test_p101_faults.py",)
ENTRIES = [
    dict(id="p101-sign", file="wp/ui/ns_amount.py", old='return MORE if sign == "+" else LESS if sign == "-" else want', new="return LESS", suites=F, rule="A1: a sign decides, a bare number does what the card was opened for"),
    dict(id="p101-heal", file="wp/ui/ns_resources.py", old="self.open_card(HP, self.heal, want=na.MORE)", new="self.open_card(HP, self.heal)", suites=F, rule="A1: 'Heal' heals"),
    dict(id="p101-play", file="wp/ui/ns_skills.py", old="        if whole:                                  #", new="        if False:                                  #", suites=F, rule="A4: a button of the editor mode is not shown in the play"),
    dict(id="p101-inside", file="wp/ui/popups.py", old="return inside(hc.place(size, beside, room, SIDES), size, room)", new="return hc.place(size, beside, room, SIDES[:1])", suites=F, rule="A5: a small window is wholly on the screen"),
    dict(id="p101-dots", file="wp/ui/creature_dots.py", old='left = h["actions"] + (-1 if i < h["actions"] else 1)', new="left = i + 1", suites=F, rule="A6: a full dot takes one action"),
    dict(id="p101-train", file="wp/commands/progression_cmds.py", old="tr.level_up_training(level) if training else 0", new="tr.level_up_training(level)", suites=F, rule="A7: unticked = no training"),
    dict(id="p101-field", file="wp/app/creature_view.py", old='return tuple(b for b in listed(session) if b["head"]["active"])', new="return listed(session)", suites=F, rule="A8: a companion let go is not in the strip"),
    dict(id="p101-pouch", file="wp/ui/gear_logic.py", old="    if not fixed and place in (gd.BAG, gd.BASE):          #", new="    if False:          #", suites=F, rule="A9: any thing may go to the unload"),
    dict(id="p101-named", file="wp/app/skill_rows.py", old="    return \"%s: %s\" % (family_word(word), sub) if sub else word", new="    return str(sid)", suites=F, rule="A10: a named skill is never said by its id"),
    dict(id="p101-groups", file="wp/app/feat_rows.py", old="if i not in groups}", new="}", suites=F, rule="A11: a weapon group is no feat"),
]
