"""The Narrative tab (package 36 P1.4; RULES/narrative.md): quests (court quests show their court as the giver),
courts, stories and quirks of the notebook. A kind switch, a table (name, state, text; the full text on hover), and
the actions through existing commands: Add (add_note), Edit text (edit_entry), Close / reopen a quest (edit_entry
done), Burn / restore a quirk (burn_quirk), Remove (remove_entry). Read-only otherwise (D25).
"""
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QLineEdit, QSpinBox

from wp.app import org_data
from wp.ui import components as cp
from wp.ui.org_cards import OrgCards
from wp.ui import popups
from wp.ui import tab_logic as tl
from wp.ui.shell_data import SHELL
from wp.ui.shell_data import SHELL
from wp.ui.tab_pages import EDIT, REMOVE, Page

KINDS = ("quest", "court", "story", "lens", "quirk")
ORGS = "org"                              # package 84: the cards of the brands, only with the brand line
COLLECTION = {"quest": "quests", "court": "courts", "story": "stories", "lens": "lenses", "quirk": "quirks"}
TEXT_FIELD = {"quest": "text", "court": "note", "story": "text", "lens": "text", "quirk": "text"}
LENS = ("minus", "plus")


class NarrativePage(Page):
    TAB = "narrative"
    COLS = ("name", "state", "text")
    ACTIONS = ("add", "card", "edit", "minus", "plus", "close", "remove")
    NEEDS_ROW = False
    FREE = ("add",)
    REMOVABLE = True
    EDITABLE = True

    def removable(self):
        """Package 40 P4: a quirk is removed with remove_taken (editor mode); notes, quests ... keep Remove."""
        row = self.selected()
        return ("quirks", row[0]) if row is not None and self.current_kind() == "quirk" else None

    def _show(self):
        super()._show()
        for k in (REMOVE, EDIT):               # package 77: they work for a quirk only, elsewhere they were silent
            self.buttons[k].setVisible(self.current_kind() == "quirk" and bool(getattr(self.session, "editor_mode", False)))

    def __init__(self, block):
        super().__init__(block)
        self.table.text_column, self.table.text_signs = 2, SHELL["big_tabs"]["line_chars"]     # package 79
        self.kind = popups.Combo()
        for k in KINDS:
            self.kind.addItem(k, k)
        self.kind.currentIndexChanged.connect(lambda _=0: self._show())
        self.name_edit, self.text_edit = QLineEdit(), QLineEdit()
        self.extra.addWidget(self.kind)
        self.extra.addWidget(self.name_edit)
        self.extra.addWidget(self.text_edit, 1)
        self.max = QSpinBox()                  # package 77: a lens is 1 of this number (narrative.md "Lens")
        self.max.setRange(1, SHELL["lens"]["most"])
        self.max.setValue(SHELL["lens"]["offer"])
        self.extra.addWidget(self.max)
        self.cards = OrgCards(self)            # package 84 A3: beside the courts, in place of the table
        self.cards.hide()
        self.layout().insertWidget(self.layout().indexOf(self.table), self.cards, 1)

    def current_kind(self):
        return self.kind.currentData() or KINDS[0]

    def show_orgs(self, shown):
        """The kind 'organisations' is in the switch only where the rule set has brands."""
        i = self.kind.findData(ORGS)
        if shown and i < 0:
            self.kind.insertItem(KINDS.index("court") + 1, ORGS, ORGS)
        elif not shown and i >= 0:
            self.kind.removeItem(i)

    def show_data(self, tr, s):
        self.show_orgs(org_data.shown(s))
        for i in range(self.kind.count()):
            k = self.kind.itemData(i)
            self.kind.setItemText(i, tr("org.block") if k == ORGS else tr("tabs_page.narrative.kind." + k))
        self.name_edit.setPlaceholderText(tr("tabs_page.narrative.name"))
        self.text_edit.setPlaceholderText(tr("tabs_page.narrative.text"))
        kind = self.current_kind()
        cards = kind == ORGS
        self.cards.setVisible(cards)
        for w in (self.table, self.name_edit, self.text_edit, self.summary):
            w.setVisible(not cards)
        self.max.setPrefix(tr("tabs_page.narrative.lens_of"))
        self.max.setToolTip(tr("tabs_page.narrative.lens_max"))
        self.max.setVisible(kind == "lens")
        if cards:
            self.max.hide()
            self.fill([], [])
            self.empty.hide()
            for b in self.buttons.values():
                b.setVisible(False)
            return self.cards.show_data(tr, s)
        for key in ("add", "card", "edit", "remove"):
            self.buttons[key].setVisible(True)
        rows = tl.narrative_rows(s.character, kind)
        self.summary.setText(tr("tabs_page.narrative.summary", n=len(rows)))
        texts = [(name, tr("tabs_page.narrative.state." + state) if state else "", text)
                 for _oid, name, state, text in rows]
        self.fill(rows, texts)
        links = s.view("links")                  # package 37: the quirk links both ways on hover
        danger = cp.danger_color(s, self.block.win)
        for r, (oid, _name, state, text) in enumerate(rows):
            tip = tl.link_tooltip(links, "quirk:" + oid, tr, danger, text) if kind == "quirk" else text
            if kind == "lens" and state:       # the end states: red at 0, green at the max, and whom to ask
                self.table.item(r, 0).setForeground(QColor(danger if state == "lens_red" else cp.good_color(s, self.block.win)))
                tip = tr("tabs_page.narrative.tip." + state)
            for c in range(self.table.columnCount()):
                self.table.item(r, c).setToolTip(tip)
        self.buttons["close"].setText(tr("tabs_page.narrative.close." + kind))
        cp.grey(self.buttons["close"], bool(rows), "no_rows")
        self.buttons["close"].setVisible(kind in ("quest", "quirk"))
        self.buttons["card"].setVisible(kind != "quirk")
        for key in LENS:
            self.buttons[key].setVisible(kind == "lens")
        for key in ("edit", "card", "remove") + tuple(LENS):
            cp.grey(self.buttons[key], bool(rows), "no_rows")
        self.buttons["remove"].setVisible(kind != "quirk")   # package 40 P4: a quirk only in the editor mode

    def act(self, key):
        kind = self.current_kind()
        if key == "add":
            more = {"max": self.max.value()} if kind == "lens" else {}
            r = self.run("add_note", kind=kind, name=self.name_edit.text().strip(), **more,
                         **{TEXT_FIELD[kind]: self.text_edit.text().strip()})
            if r.ok:
                self.name_edit.clear()
                self.text_edit.clear()
            return r
        row = self.selected()
        if row is None:
            return None
        oid, _name, state, text = row
        if key == "edit" and text and not self.text_edit.text().strip():       # package 77: an empty field erased the text
            self.text_edit.setText(text)
            self.text_edit.setFocus()
            return self.say("tabs_page.narrative.edit_hint")
        if key == "edit":
            return self.run("edit_entry", collection=COLLECTION[kind], oid=oid,
                            **{TEXT_FIELD[kind]: self.text_edit.text().strip()})
        if key in LENS:
            return self.run("change_lens", lid=oid, delta=1 if key == "plus" else -1)
        if key == "card" and self.block.win is not None:         # package 77: the name, the level of a court, the max of a lens
            from wp.ui.form_dialog import open_form
            return open_form(self.block.win, COLLECTION[kind], oid, title=self._tr("tabs_page.narrative.kind." + kind))
        if key == "remove":
            return self.run("remove_entry", collection=COLLECTION[kind], oid=oid)
        if kind == "quest":
            return self.run("edit_entry", collection="quests", oid=oid, done=state != "done")
        if kind == "quirk":
            return self.run("burn_quirk", kid=oid, burned=state != "burned")
        return None
