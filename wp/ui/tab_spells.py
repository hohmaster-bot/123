"""The Spells tab (package 42 P5): the character's spells grouped by circle (a title row per circle, then its spells:
name, classes, upgrades), the spell text on hover and under the table for the selected spell (expand). In the editor
mode Edit (the generic form of the spell, D40) and Remove (remove_taken; journal, undo). No spell rule is computed
here: the rows come from wp/ui/tab_logic.spell_rows (the stored records as they are).
Package 51 (G4, GP01, GP29): "Cast" casts the selected spell (command cast_spell with its id: mana, balance, overload,
the slot or the cantrip charge); "Cantrip" casts circle 0 (the selected cantrip, else a cantrip without a record) and
spends the class cantrip charge. The hover of a spell and the result message show the live numbers of the core
(wp/app/ui_data.cast_offer: a dry run of cast_spell + the spell views): circle, spell DC, mana, balance, overload,
a short balance (OT, pain, concentration DC), the armor penalty and the failure chance. A failure chance asks the
player's roll after the cast (resolve_spell_failure; the program rolls nothing).
"""
from PySide6.QtWidgets import QLabel

from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import tab_logic as tl
from wp.ui.tab_pages import Page

NEWLINE = "\n"


class SpellsPage(Page):
    TAB = "spells"
    COLS = ("name", "classes", "upgrades")
    ACTIONS = ("cast", "cantrip")
    NEEDS_ROW = False
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.details = QLabel()
        self.details.setWordWrap(True)
        self.details.setObjectName("muted")
        self.layout().addWidget(self.details)
        self.table.itemSelectionChanged.connect(self.show_details)
        self.last = None                   # the last cast offer (tests)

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
            if spid:
                self.table.item(r, 0).setToolTip(self.spell_tip(tr, s, spid, text))
        cant = ui_data.cast_offer(s, circle=0)
        self.buttons["cantrip"].setToolTip(NEWLINE.join(tl.cast_lines(tr, cant)) + self._refusal_line(cant))
        if cant.get("cantrips") is not None:
            self.buttons["cantrip"].setText(tr("tabs_page.spells.cantrip_left", cur=cant["cantrips"][0],
                                               max=cant["cantrips"][1]))
        self.show_details()

    def _refusal_line(self, o):
        if o.get("refusal") is None:
            return ""
        lang = self.block.win.lang() if self.block.win is not None else i18n.BASE
        return NEWLINE + self._tr("cast.refused", why=i18n.text_for(o["refusal"], lang))

    def spell_tip(self, tr, s, spid, text):
        """The hover: the spell text, then the live numbers of its cast (package 51, GP29)."""
        o = ui_data.cast_offer(s, spid=spid)
        lines = ([text] if text else []) + tl.cast_lines(tr, o)
        return NEWLINE.join(lines) + self._refusal_line(o)

    def show_details(self):
        row = self.selected()
        spid, _c, _n, _cl, _u, text = row if row is not None else ("", 0, "", (), (), "")
        self.details.setText(text if spid else "")

    def act(self, key):
        row = self.selected()
        spid = row[0] if row is not None else ""
        if key == "cast":
            return self.cast(spid) if spid else None
        if key == "cantrip":
            return self.cast(spid if spid and int(row[1]) == 0 else "", circle=0)
        return None

    def cast(self, spid="", circle=0):
        """Cast through the core (one command: journal, undo); the result shows the core numbers."""
        win, tr, s = self.block.win, self._tr, self.session
        o = self.last = ui_data.cast_offer(s, spid=spid, circle=circle)
        params = {"spid": spid} if spid else {"circle": int(circle)}
        r = self.run("cast_spell", **params)
        if r is None or not r.ok or win is None:
            return r
        name = o["name"] or tr("tabs_page.spells.cantrip_name")
        win.info(tr("cast.title", name=name), NEWLINE.join(tl.cast_lines(tr, o)))
        if o.get("failure_applies") and o.get("failure_pct"):
            failed = win.ask(tr("cast.failure_ask", pct=o["failure_pct"]))
            r2 = self.run("resolve_spell_failure", failed=bool(failed))
            if r2 is not None and r2.ok and failed:
                win.info(tr("cast.title", name=name), tr("cast.failed." + o["failure_mode"]))
        return r
