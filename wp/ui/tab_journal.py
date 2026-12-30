"""The Journal tab of the right column (package 35 P2; UI_WISHES "Classic screen v2" points 9, 10; D29).

Lines from the Session: the short mode shows the lines in memory (journal_short_max), the full mode the whole journal
with the archive (Session.full_log); newest first; a filter by kind (the journal kinds) and by text; Undo / Redo
through the Session stack (enabled by can_undo / can_redo); the mode switch short / full (the app setting
journal_mode, a settings command); a note field: the command journal_note (a journal line with the player's text).
Package 64 (owner 2026-12-15, Q448): every line in the player's language (wp/app/journal_text.py: the command's name and
its values by name, never the command id); the text filter searches that line too.
Read-only otherwise: nothing else changes the character (D25).
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QPushButton,
                               QVBoxLayout, QWidget)

from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import popups
from wp.ui import strip_logic as sl
from wp.ui import tab_pages
from wp.ui import components as cp

MODES = ("short", "full")


class JournalPage(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.session, self._tr = block, None, None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        top = QHBoxLayout()
        self.kind = popups.Combo()
        self.kind.currentIndexChanged.connect(lambda _=0: self._show())
        self.text = QLineEdit()
        self.text.textChanged.connect(lambda _="": self._show())
        self.mode = popups.Combo()
        self.mode.activated.connect(self.set_mode)
        top.addWidget(self.kind)
        top.addWidget(self.text, 1)
        top.addWidget(self.mode)
        self.expand_button = tab_pages.expand_button(lambda: tab_pages.toggle(self.block, "journal"))   # package 79
        top.addWidget(self.expand_button)
        lay.addLayout(top)
        buttons = QHBoxLayout()
        self.undo_button, self.redo_button = QPushButton(), QPushButton()
        for b, fn in ((self.undo_button, self.undo), (self.redo_button, self.redo)):
            b.setObjectName("small")
            b.clicked.connect(fn)
            buttons.addWidget(b)
        buttons.addStretch(1)
        lay.addLayout(buttons)
        self.list = QListWidget()
        lay.addWidget(self.list, 1)
        note = QHBoxLayout()
        self.note = QLineEdit()
        self.note_button = QPushButton()
        self.note_button.setObjectName("small")
        self.note_button.clicked.connect(lambda: self.add_note(self.note.text()))
        note.addWidget(self.note, 1)
        note.addWidget(self.note_button)
        lay.addLayout(note)
        self.kinds = ("",) + ui_data.journal_kinds()
        for _ in self.kinds:
            self.kind.addItem("")
        for _ in MODES:
            self.mode.addItem("")
        self.lines, self.open_fights = [], set()
        self.list.itemClicked.connect(self.toggle_fight)        # package 84 L3: a fight is one line, a press opens it
        self.list.itemActivated.connect(self.toggle_fight)

    def toggle_fight(self, item):
        fight = item.data(Qt.UserRole)
        if fight is not None:
            self.open_fights ^= {fight}
            self._show()

    def retranslate(self, tr):
        self._tr = tr
        for i, k in enumerate(self.kinds):
            self.kind.setItemText(i, tr("journal.kind." + (k or "all")))
        for i, m in enumerate(MODES):
            self.mode.setItemText(i, tr("journal.mode." + m))
        self.text.setPlaceholderText(tr("journal.filter"))
        self.undo_button.setText(tr("journal.undo"))
        self.redo_button.setText(tr("journal.redo"))
        self.note.setPlaceholderText(tr("journal.note"))
        self.note_button.setText(tr("journal.add_note"))
        self.sync_expand()
        self._show()

    def sync_expand(self):
        if self._tr is not None:
            self.expand_button.setText(self._tr("tabs_page.collapse" if tab_pages.is_expanded(self.block)
                                                else "tabs_page.expand"))

    def refresh(self, session):
        self.session = session
        self._show()

    def source(self):
        s = self.session
        if s is None or s.character is None:
            return ()
        if s.setting("journal_mode") == MODES[1]:
            return s.full_log()
        return s.journal_view(count=int(s.setting("journal_short_max")))

    def _show(self):
        if self._tr is None or self.session is None:
            return
        s = self.session
        self.mode.setCurrentIndex(MODES.index(s.setting("journal_mode")))
        cp.grey(self.undo_button, s.can_undo(), "no_undo")
        cp.grey(self.redo_button, s.can_redo(), "no_redo")
        from wp.app import journal_text as jt
        lang = s.setting("language") if s.setting("language") in i18n.LANGS else i18n.BASE
        log = self.source()
        kind, text = self.kinds[max(0, self.kind.currentIndex())], self.text.text()
        self.lines = sl.journal_lines(log, kind, text, lambda e: jt.line(e, lang, s.character))
        row = self.list.currentRow()
        self.list.clear()
        from wp.app import ability_hits as ah     # package 64: the time as the player reads it (14.12.2026 13:07)
        fights, seen = sl.fights(log), set()
        rounds = {}
        for e in log:
            if e.seq in fights:
                rounds[fights[e.seq]] = max(rounds.get(fights[e.seq], 1), e.round)
        for e in self.lines:
            fight = fights.get(e.seq)
            opened = fight in self.open_fights or bool(kind or text)       # a search looks inside
            if fight is not None and fight not in seen:
                seen.add(fight)
                n = rounds[fight]
                head = QListWidgetItem("%s  %s %s" % (ah.when_text(e.at) or "-", "\u25be" if opened else "\u25b8",
                                                      i18n.plural("journal.fight", n, lang)))
                head.setData(Qt.UserRole, fight)
                self.list.addItem(head)
            if fight is None or opened:
                self.list.addItem("%s%s  [%s]  %s" % ("    " if fight is not None else "", ah.when_text(e.at) or "-",
                                                     self._tr("journal.kind." + e.kind), jt.line(e, lang, s.character)))
        if 0 <= row < self.list.count():
            self.list.setCurrentRow(row)

    # ------------------------------------------------------------ actions (Session only)
    def set_mode(self, index):
        return self.block.win.set_setting("journal_mode", MODES[index]) if self.block.win is not None else None

    def undo(self):
        return self.block.step(self.session.undo())

    def redo(self):
        return self.block.step(self.session.redo())

    def add_note(self, text):
        r = self.block.run("journal_note", text=str(text))
        if r.ok:
            self.note.clear()
        return r
