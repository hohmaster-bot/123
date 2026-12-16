"""Break registry: package 72 (RULES/buffs.md "Filters and colours", "How a status starts", "When a status ends";
RULES/gear.md the weight in balks): the kinds of a status, the boxes, the ends, the weight and the price scale."""
M, U = ("model/test_pkg72a.py",), ("ui/test_p72.py",)
SK, SL, UL = "wp/model/status_kinds.py", "wp/app/status_list.py", "wp/ui/status_list.py"
RC, SC, EF = "wp/commands/resource_cmds.py", "wp/commands/status_cmds.py", "wp/core/effects.py"

ENTRIES = [
    # ------------------------------------------------------------ A: the filters
    dict(id="p72-kind-stance", file=SK, old="    if f.is_stance:\n        return STANCE", new="    if f.is_stance:\n        return FEAT",
         suites=M, rule="A: a stance is its own kind"),
    dict(id="p72-kind-item", file=SK, old="        return ITEM\n", new="        return OWN\n", suites=M,
         rule="A: the status of a consumable is an item one"),
    dict(id="p72-kind-old-save", file=SK, old="        return shipped_kind(src[len(CATALOG):]) or OWN", new="        return OWN", suites=M,
         rule="A: a catalog status of an old save keeps its kind"),
    dict(id="p72-present", file=SK, old="    return tuple(k for k in SOURCE_KINDS if k in have)", new="    return SOURCE_KINDS",
         suites=M + U, rule="A: only the kinds that have statuses now"),
    dict(id="p72-filter-own", file=UL, old="        self.mode, self.off_open = mode, None", new="        self.mode, self.off_open = sl.ALL, None",
         suites=U, rule="A: a filter shows only its kind"),
    dict(id="p72-basic-ready", file=UL, old="(sl.basics(self.session) if self.mode == sl.BASIC else ())", new="()", suites=U,
         rule="A: the tab Basic offers the conditions of the catalog"),
    # ------------------------------------------------------------ B: the look
    dict(id="p72-colour", file=UL, old='self.setProperty("src", it.kind)', new='self.setProperty("src", "other")', suites=U,
         rule="B: the colour of the box by the source kind"),
    dict(id="p72-narrow", file=UL, old="        self.full = not self.isVisible() or self.content_height(room) <= high",
         new="        self.full = True", suites=U, rule="B: no room = the name alone"),
    dict(id="p72-rounds-left", file=UL, old="        self.info.setVisible(full and bool(self.info.text()))",
         new="        self.info.setVisible(False)", suites=U, rule="B: with room the rounds left are shown"),
    dict(id="p72-hover-end", file=SL, old='        lines.append(tr("statuses.tip.end", end=tr(key, values=values)))', new="        pass",
         suites=U, rule="B: the hover says when it ends"),
    dict(id="p72-click", file=UL, old="        page.page.show_status(it.key)\n", new="", suites=U, rule="B: a click opens the window on it"),
    # ------------------------------------------------------------ C: how it starts
    dict(id="p72-cast", file="wp/ui/tab_spells.py", old="            self.start_statuses(spid)\n", new="            pass\n", suites=U,
         rule="C: the status of a cast spell starts by itself"),
    dict(id="p72-cast-debuff", file="wp/app/spell_self.py", old=" if row.kind != ef.DEBUFF)", new=")", suites=U,
         rule="C: a debuff of the cast spell is not put on the caster"),
    dict(id="p72-block-by-name", file="wp/model/spell_blocks.py", old=' or _shipped().get(sp.name.strip().lower(), ())', new="", suites=U,
         rule="C: a spell learned by name has the block of the catalog"),
    dict(id="p72-plain", file="wp/app/spell_self.py", old="    if not out:\n", new="    if False:\n", suites=M + U,
         rule="C: a spell without a status block gives a plain status"),
    dict(id="p72-own-twice", file="wp/app/status_add.py", old="    return sk.OWN if not have else", new="    return sk.OWN if True else", suites=M,
         rule="C: two own statuses of one name are two"),
    dict(id="p72-own-end", file="wp/app/status_add.py", old="        return str(n) if n else se.BY_HAND", new="        return se.BY_HAND",
         suites=U, rule="C: a ready status brings its own rounds into the field"),
    # ------------------------------------------------------------ D: how it ends
    dict(id="p72-short-rest", file=RC, old="    new = replace(new, statuses=ef.end_at(new.statuses, ef.SHORT_REST))", new="    pass",
         suites=M + U, rule="D: the short rest ends its statuses"),
    dict(id="p72-long-rest", file=RC, old=" or (s.active and s.duration == ef.LONG_REST)]", new="]", suites=M + U,
         rule="D: the long rest ends its statuses"),
    dict(id="p72-only-own-end", file=EF, old="deactivate(s) if s.duration == duration and s.active else s",
         new="deactivate(s) if s.active else s", suites=M + U, rule="D: a button ends only its own statuses"),
    dict(id="p72-default", file="wp/app/status_end.py", old="        return BY_HAND, 0\n", new='        return "end_of_combat", 0\n',
         suites=M, rule="D: nothing chosen = by hand"),
    dict(id="p72-zero-rounds", file="wp/app/status_end.py", old="    if not raw.isdigit() or int(raw) < 1:", new="    if not raw.isdigit():", suites=M,
         rule="D: 0 rounds is refused"),
    dict(id="p72-edit-from-now", file="wp/commands/edit_cmds.py", old="        new_rec = _status_end(new_rec)", new="        pass",
         suites=M + U, rule="D: a running status with a new end counts from now"),
    dict(id="p72-chosen-end", file=SC, old="    if st.nominal_rounds or have.nominal_rounds or chosen:",
         new="    if st.nominal_rounds or have.nominal_rounds:", suites=M, rule="D: the end picked now counts for an old entry too"),
    dict(id="p72-temp-hp", file=EF, old="    return status.duration == TICKS or status.duration in PICKED_ENDS",
         new="    return status.duration in (TICKS, END_OF_COMBAT, INFINITE)", suites=M,
         rule="D: the temp HP of a status until a rest live with it"),
]
