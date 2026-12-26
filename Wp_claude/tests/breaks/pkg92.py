"""Breaks of package 92: what the full test as a player repaired."""
PC = ["app/test_p92.py"]
PU = ["ui/test_p92_ui.py"]

ENTRIES = [
    dict(id="p92-classes", file="wp/app/creation_view.py", old=' if e["id"] in mine]\n    return tuple(sorted(found', new=']\n    return tuple(sorted(found',
         suites=PC, rule="the creation offers the classes of the rule set only"),
    dict(id="p92-chosen", file="wp/app/creation_view.py", old='listed(session, "classes")} | {chosen}', new='listed(session, "classes")}', suites=PC,
         rule="the chosen class stays in the list"),
    dict(id="p92-held", file="wp/ui/undo_keys.py", old="        if other or self.count == 1 and (time.monotonic() - self.done_at) * 1000 > WAITED_MS:",
         new="        if True:", suites=PU, rule="a held key draws the window once"),
    dict(id="p92-times", file="wp/app/steps.py", old="for _i in range(min(times, len(source))):", new="for _i in range(1):", suites=PU,
         rule="every press of a held key is a step"),
    dict(id="p92-once", file="wp/ui/status_blocks.py", old="            if self.session.character.in_combat:       # package 92", new="            if False:       # package 92",
         suites=["ui/test_p88w.py"], rule="in a combat the reminders do not repeat the buttons of the pace"),
    dict(id="p92-words", file="wp/i18n/ru.json", old='"creation.group.reind_style": ', new='"creation.group.reind_style_x": ', suites=PC,
         rule="a set of abilities has its words, never its code"),
    dict(id="p92-free", file="wp/app/creation_things.py", old=' if worse else tr("creation.not_proficient_free")', new="", suites=PC,
         rule="no penalty of zero is told"),
    dict(id="p92-strip", file="wp/ui/status_blocks.py", old="            more = max(more, self._strip_height(self.room(width)) + self.box.spacing())",
         new="            more = self.content_height(self.room(width)) + self.box.spacing()", suites=PU,
         rule="the reminders under the strip of the start of a combat never push the combat block out of the window"),
]
