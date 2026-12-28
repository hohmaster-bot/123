"""Package 94: the breaks of the new main screen: one of several, hiding, where a hit goes, the card of a number, the arrangement."""
M = ("ui/test_p94_screen.py",)
C = ("ui/test_p94_card.py",)
ENTRIES = [
    dict(id="p94-one-of-several", file="wp/commands/main_cmds.py",
         old="tuple(ef.deactivate(s) if s in gone else s for s in ch.statuses)", new="ch.statuses", suites=M,
         rule="B.7: another enemy switches the first one off"),
    dict(id="p94-hide-at-thing", file="wp/commands/main_cmds.py",
         old="replace(i, hidden_techniques=_with(i.hidden_techniques, oid, on)) if i.iid == iid else i", new="i", suites=M,
         rule="B.7: what is hidden is kept at the thing"),
    dict(id="p94-parry-hardness", file="wp/app/hit_where.py",
         old="    return h + (it.parry_hardness if", new="    return h + (0 if", suites=M, rule="B.11: the line before the hit counts the parry hardness"),
    dict(id="p94-throw-count", file="wp/app/throw_way.py",
         old="    return COPY if session.setting(COPIES) else COUNT", new="    return COPY", suites=M,
         rule="B.12: both old values are read into the one setting"),
    dict(id="p94-auto", file="wp/ui/screen_pick.py",
         old="    return NEW if untouched(win.session) else OLD", new="    return NEW", suites=M,
         rule="a changed arrangement stays as the player left it"),
    dict(id="p94-reset", file="wp/commands/source_cmds.py",
         old="    left = tuple(x for x in ch.source_rows if x.number != number)", new="    left = ch.source_rows", suites=C,
         rule="B.10: as the rules say takes every row of the hand of this number"),
    dict(id="p94-typed-over", file="wp/commands/source_cmds.py",
         old="    value = old.value + int(delta)\n", new="    value = int(delta)\n", suites=C,
         rule="B.10: typed again = the same row changes"),
]
