"""Package 101 (queue task 82): the breaks of the faults found by hand and of the main screen."""
F, B = ("ui/test_p101_faults.py",), ("ui/test_p101_screen.py",)
ENTRIES = [
    dict(id="p101-sign", file="wp/ui/ns_amount.py", old='return MORE if sign == "+" else LESS if sign == "-" else want', new="return LESS", suites=F, rule="A1: a sign decides, a bare number does what the card was opened for"),
    dict(id="p101-heal", file="wp/ui/ns_resources.py", old="self.open_card(HP, self.heal, want=na.MORE)", new="self.open_card(HP, self.heal)", suites=F, rule="A1: 'Heal' heals"),
    dict(id="p101-play", file="wp/ui/ns_skills.py", old="        if whole:                                  #", new="        if False:                                  #", suites=F, rule="A4: a button of the editor mode is not shown in the play"),
    dict(id="p101-inside", file="wp/ui/popups.py", old="return inside(hc.place(size, beside, room, SIDES), size, room)", new="return hc.place(size, beside, room, SIDES[:1])", suites=F, rule="A5: a small window is wholly on the screen"),
    dict(id="p101-dots", file="wp/ui/creature_dots.py", old='left = h["actions"] + (-1 if i < h["actions"] else 1)', new="left = i + 1", suites=F, rule="A6: a full dot takes one action"),
    dict(id="p101-train", file="wp/commands/progression_cmds.py", old="tr.level_up_training(level) if training else 0", new="tr.level_up_training(level)", suites=F, rule="A7: unticked = no training"),
    dict(id="p101-field", file="wp/app/creature_view.py", old='if b["head"]["active"] and not (b["head"]["down"]', new='if not (b["head"]["down"]', suites=F, rule="A8: a companion let go is not in the strip"),
    dict(id="p101-pouch", file="wp/ui/gear_logic.py", old="    if not fixed and place in (gd.BAG, gd.BASE):          #", new="    if False:          #", suites=F, rule="A9: any thing may go to the unload"),
    dict(id="p101-named", file="wp/app/skill_rows.py", old="    return \"%s: %s\" % (family_word(word), sub) if sub else word", new="    return str(sid)", suites=F, rule="A10: a named skill is never said by its id"),
    dict(id="p101-groups", file="wp/app/feat_rows.py", old="if i not in groups}", new="}", suites=F, rule="A11: a weapon group is no feat"),
    dict(id="p101-esc", file="wp/ui/window.py", old="(self.big.escape() or self.creatures.leave())", new="self.big.escape()", suites=B, rule="B1: Esc leaves the page of a creature"),
    dict(id="p101-cross", file="wp/ui/ns_button.py", old="pos.x() >= self.width() - self.part()", new="False", suites=B, rule="B2: a press on the cross takes the status off"),
    dict(id="p101-held", file="wp/model/links.py", old="left = tuple(s for s in ch.statuses if not s.held_by.startswith(INJURY) or holder_present(ch, s.held_by))", new="left = ch.statuses", suites=B, rule="B9: healed = the status of the injury goes"),
    dict(id="p101-most", file="wp/ui/ns_skills.py", old="self.table.setMaximumWidth(round(nw.MOST * self.scale()))", new="self.table.setMaximumWidth(round(9 * nw.MOST * self.scale())); self.view.hide()", suites=B, rule="B8: no line longer than 700 px"),
    dict(id="p101-rank", file="wp/ui/ns_number.py", old="**({\"source\": FREE} if free else {})", new="**{}", suites=B, rule="B11: a rank is free in the editor mode"),
    dict(id="p101-source", file="wp/app/source_words.py", old="    if held is not None:", new="    if False:", suites=B, rule="B10: what the ability hangs on is said first"),
    dict(id="p101-machine", file="wp/app/creature_view.py", old=' and not (b["head"]["down"] and b["head"]["keeps"])', new="", suites=B, rule="B13: a destroyed Alfa is gone"),
]
