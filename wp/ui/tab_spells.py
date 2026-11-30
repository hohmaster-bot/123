"""The Spells tab (package 42 P5): the character's spells grouped by circle (a title row per circle, then its spells:
name, classes, upgrades), the spell text on hover and under the table for the selected spell (expand). In the editor
mode Edit (the generic form of the spell, D40) and Remove (remove_taken; journal, undo). No spell rule is computed
here: the rows come from wp/ui/tab_logic.spell_rows (the stored records as they are).
"""
from PySide6.QtWidgets import QLabel

from wp.ui import tab_logic as tl
from wp.ui.tab_pages import Page


class SpellsPage(Page):
    TAB = "spells"
    COLS = ("name", "classes", "upgrades")
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.details = QLabel()
        self.details.setWordWrap(True)
        self.details.setObjectName("muted")
        self.layout().addWidget(self.details)
        self.table.itemSelectionChanged.connect(self.show_details)

    def removable(self):
        row = self.selected()
        return None if row is None or not row[0] else ("spells", row[0])

    def show_data(self, tr, s):
        rows = tl.spell_rows(s.character.spells)
        n = sum(1 for r in rows if r[0])
        self.summary.setText(tr("tabs_page.spells.summary", n=n))
        texts = []
        for spid, circle, name, classes, upgrades, _text in rows:
            if not spid:
                texts.append((tr("tabs_page.spells.circle", n=circle), "", ""))
            else:
                texts.append(("    " + name, ", ".join(classes),
                              ", ".join("%s (%d)" % (u, slots) for u, slots in upgrades)))
        self.fill(rows, texts)
        for r, (spid, _c, _n, _cl, _u, text) in enumerate(rows):
            if spid and text:
                self.table.item(r, 0).setToolTip(text)
        self.show_details()

    def show_details(self):
        row = self.selected()
        spid, _c, _n, _cl, _u, text = row if row is not None else ("", 0, "", (), (), "")
        self.details.setText(text if spid else "")

    def act(self, key):
        return None
