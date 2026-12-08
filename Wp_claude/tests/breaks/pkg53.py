"""Break registry: package 53 (spells: the database, the list, the cast, the edit, the upgrades; Q383 the focus armor
removes only the armor extra cost; Q382 the race stat choice)."""
M = ("model/test_pkg53a.py",)
U = ("ui/test_p53.py",)

ENTRIES = [
    # p53-cast-short-warn / p53-cast-short-floor removed in package 54: owner decision 2 reverted the short cast
    # (refused now; the breaks p54-refuse-mana / p54-refuse-slot guard it)
    dict(id="p53-own-mana-cost", file="wp/commands/combat_cmds.py",
         old="        if mana_cost is None and sp.mana_cost is not None:", new="        if False:", suites=M,
         rule="Edit: the own mana cost of a spell is the cast cost"),
    dict(id="p53-card-copied", file="wp/commands/catalog_take_cmds.py",
         old='               **{k: str(entry.get(k, "") or "") for k in SPELL_CARD})', new="               )",
         suites=M, rule="the spell card (range, duration, save ...) comes with the catalog spell"),
    dict(id="p53-armor-normal-cost", file="wp/commands/combat_cmds.py",
         old="            extra = sv.mana_penalty(ch)", new="            extra = 0", suites=M,
         rule="outside the focus armor the armor spell penalty is paid (gear.md Armor)"),
    dict(id="p53-row-buttons", file="wp/ui/tab_spells.py", old="            self._row_buttons(tr, s, out)",
         new="            pass", suites=U, rule="owner decision 1: the row buttons of the spell (package 54: Cast / Metamagic)"),
    dict(id="p53-edit-play-form", file="wp/ui/tab_spells.py",
         old='        form = "spells" if getattr(self.session, "editor_mode", False) else "spells_own"',
         new='        form = "spells"', suites=U, rule="free changes only in the editor mode; in play the short form"),
    dict(id="p53-upgrade-preview", file="wp/ui/tab_spells.py",
         old="        dlg.preview = lambda raws: self.upgrade_text(raws)", new="        dlg.preview = None", suites=U,
         rule="owner decision 2: the upgrade price and the changed numbers are shown before buying"),
    dict(id="p53-circle-filter", file="wp/app/spell_data.py",
         old="(circle is None or r[CIRCLE] == int(circle))", new="(True)", suites=U,
         rule="the spell list filter by circle"),
    dict(id="p53-add-editor-only", file="wp/ui/tab_spells.py",
         old='self.buttons["add"].setVisible(not known and bool(getattr(s, "editor_mode", False)))',
         new='self.buttons["add"].setVisible(not known)', suites=U,
         rule="free changes only in the editor mode: Add (free) is hidden in play"),
]
