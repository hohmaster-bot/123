"""Package 78 part D: the window "Characters" (menu Character > Characters...): the list of characters and Open,
Rename, Copy, Delete (into the trash folder), Make a backup, Back from a backup... The work is wp/app/characters.py;
refusals are shown in words. Non-blocking like the other dialogs (window.quiet: built, not shown)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QHeaderView, QLabel, QListWidget, QPushButton, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from wp.app import characters as chars
from wp.app.session import CommandError
from wp.ui import components as cp
from wp.ui.dialog_size import SizedDialog
from wp.ui.flow_layout import FlowLayout

COLUMNS = ("name", "klass", "level", "changed")
ACTIONS = ("open", "rename", "copy", "delete", "backup", "restore")


class CharactersDialog(SizedDialog, QDialog):
    LEAST = (640, 420)

    def __init__(self, win):
        super().__init__(win)
        self.win, self.session = win, win.session
        tr = win.tr
        self.setWindowTitle(tr("characters.title"))
        lay = QVBoxLayout(self)
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels([tr("characters.col." + c) for c in COLUMNS])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for i in range(1, len(COLUMNS)):
            self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeToContents)
        self.table.itemSelectionChanged.connect(self._selected)
        self.table.itemDoubleClicked.connect(lambda _it: self.act("open"))
        lay.addWidget(self.table, 1)
        bar = QWidget()
        flow = FlowLayout(bar)
        self.buttons = {}
        for key in ACTIONS:
            b = QPushButton(tr("characters." + key))
            b.clicked.connect(lambda _=False, k=key: self.act(k))
            self.buttons[key] = b
            flow.addWidget(b)
        self.new_button = QPushButton(tr("characters.new"))
        self.new_button.clicked.connect(lambda _=False: self.create_new())
        flow.addWidget(self.new_button)
        lay.addWidget(bar)
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        self.close_button = QPushButton(tr("gear.card.close"))
        self.close_button.clicked.connect(self.reject)
        lay.addWidget(self.close_button, 0, Qt.AlignRight)
        self.rows = ()
        self.fill()
        self.setup_size(win, "characters")

    # ------------------------------------------------------------ the list
    def fill(self, keep=""):
        keep = keep or self.name()
        self.rows = chars.rows(self.session)
        tr = self.win.tr
        self.table.setRowCount(len(self.rows))
        for r, row in enumerate(self.rows):
            shown = row.name if row.title in ("", row.name) else tr("characters.named", name=row.title, file=row.name)
            if row.broken:
                shown = tr("characters.broken", name=row.name)
            if row.open:
                shown = tr("characters.is_open", name=shown)
            cells = (shown, row.klass, str(row.level) if row.level else "", row.changed)
            for c, text in enumerate(cells):
                self.table.setItem(r, c, QTableWidgetItem(text))
        self.pick(keep)

    def pick(self, keep=""):
        """Select the row of the name, else the open character, else the first row (package 79: the window never shows a
        row that only looks selected while every button is grey)."""
        names = [row.name for row in self.rows]
        if names:
            opened = next((i for i, row in enumerate(self.rows) if row.open), 0)
            self.table.selectRow(names.index(keep) if keep in names else opened)
        self._selected()

    def showEvent(self, e):
        super().showEvent(e)
        if not self.name():
            self.pick()

    def name(self):
        picked = self.table.selectionModel().selectedRows() if getattr(self, "rows", None) else []
        return self.rows[picked[0].row()].name if picked and picked[0].row() < len(self.rows) else ""

    def select(self, name):
        self.table.selectRow([r.name for r in self.rows].index(name))

    def _selected(self):
        for b in self.buttons.values():
            cp.grey(b, bool(self.name()), "no_hero_row")

    # ------------------------------------------------------------ actions
    def create_new(self):
        """Package 82: the creation window in place of this one."""
        from wp.ui.creation_start import new_character
        self.reject()
        return new_character(self.win)

    def act(self, key):
        name = self.name()
        if not name:
            return None
        try:
            return getattr(self, "_" + key)(name)
        except (CommandError, OSError) as e:
            if isinstance(e, OSError):
                self.win.message(self.win.tr("characters.failed", error=str(e)))
            else:
                self.win.refusal(e)
            self.fill()
            return None

    def _done(self, text, keep=""):
        self.note.setText(text)
        self.fill(keep)
        return True

    def _open(self, name):
        if self.win.files.open_name(name):
            self.accept()
            return True
        return False

    def _rename(self, name):
        new = self.win.ask_text(self.win.tr("characters.rename"), self.win.tr("characters.new_name", name=name)).strip()
        if not new or new == name:
            return None
        opened = self.session.name == name
        chars.rename(self.session, name, new)
        if opened:
            self.win.set_setting("last_character", new)
            self.win.character_changed()
        return self._done(self.win.tr("characters.renamed", name=new), new)

    def _copy(self, name):
        new = self.win.ask_text(self.win.tr("characters.copy"), self.win.tr("characters.new_name", name=name)).strip()
        if not new:
            return None
        chars.copy(self.session, name, new)
        return self._done(self.win.tr("characters.copied", name=new), new)

    def _delete(self, name):
        if not self.win.ask(self.win.tr("characters.delete_ask", name=name)):
            return None
        opened = self.session.name == name
        chars.delete(self.session, name)
        if opened:
            self._open_another()
        return self._done(self.win.tr("characters.deleted", name=name))

    def _open_another(self):
        """The deleted one was open: the first character that opens, else the start of the program (a new demo)."""
        for other in self.session.list_characters():
            if self.win.files.open_name(other):
                return
        from wp.ui.app import start_character
        start_character(self.win)

    def _backup(self, name):
        chars.backup_now(self.session, name)
        return self._done(self.win.tr("characters.backup_done", name=name), name)

    def _restore(self, name):
        copies = chars.backups(self.session, name)
        if not copies:
            self.win.message(self.win.tr("characters.no_backups", name=name))
            return None
        dlg = BackupsDialog(self, name, copies)
        self.win.backups_dialog = dlg
        if not self.win.quiet:
            dlg.open()
        return dlg

    def restore_from(self, name, path, when):
        try:
            chars.restore(self.session, name, path)
        except (CommandError, OSError) as e:
            if isinstance(e, OSError):
                self.win.message(self.win.tr("characters.failed", error=str(e)))
            else:
                self.win.refusal(e)
            return False
        if self.session.name == name:
            self.win.character_changed()
        return self._done(self.win.tr("characters.restored", name=name, when=when), name)


class BackupsDialog(SizedDialog, QDialog):
    """The backups of one character by date, the newest first."""
    LEAST = (380, 300)

    def __init__(self, parent, name, copies):
        super().__init__(parent)
        tr = parent.win.tr
        self.parent_, self.name, self.copies = parent, name, copies
        self.setWindowTitle(tr("characters.restore_title", name=name))
        lay = QVBoxLayout(self)
        head = QLabel(tr("characters.restore_hint"))
        head.setWordWrap(True)
        lay.addWidget(head)
        self.list = QListWidget()
        self.list.addItems([c.when for c in copies])
        self.list.setCurrentRow(0)
        lay.addWidget(self.list, 1)
        bar = QWidget()
        flow = FlowLayout(bar)
        self.ok_button = QPushButton(tr("characters.restore_do"))
        self.cancel_button = QPushButton(tr("dialog.cancel"))
        self.ok_button.clicked.connect(lambda _=False: self.restore())
        self.cancel_button.clicked.connect(self.reject)
        flow.addWidget(self.ok_button)
        flow.addWidget(self.cancel_button)
        lay.addWidget(bar)
        self.setup_size(parent.win, "backups")

    def restore(self):
        copy = self.copies[max(0, self.list.currentRow())]
        self.accept()
        return self.parent_.restore_from(self.name, copy.path, copy.when)


def open_characters(win):
    dlg = CharactersDialog(win)
    win.characters_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
