"""Character > New character: the name and the look (package 76 C, owner, Q516): the look of the program is chosen, the design of
any character and the saved ones are offered too; the new character gets its own copy of it, never the things. Without any
design there is nothing to choose and only the name is asked."""
from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QLabel, QLineEdit, QVBoxLayout

from wp.ui.dialog_size import SizedDialog

SHIPPED = ""


def looks(win):
    """((the text, the id of the design), ...): the look of the program first."""
    tr = win.tr
    rows = [(tr("designs.row", name=name, who=tr("designs.used", who=", ".join(users)) if users else tr("designs.unused")), did)
            for did, name, _live, users in win.session.designs_view()["designs"]]
    return ((tr("designs.shipped"), SHIPPED),) + tuple(rows)


class NewCharacter(SizedDialog, QDialog):
    def __init__(self, win):
        super().__init__(win)
        tr, rows = win.tr, looks(win)
        self.setWindowTitle(tr("menu.new_character"))
        lay = QVBoxLayout(self)
        self.name, self.look, self.look_title, self.note = QLineEdit(), QComboBox(), QLabel(tr("designs.new_ask")), QLabel(
            tr("designs.new_note"))
        lay.addWidget(QLabel(tr("shell.new_name")))
        lay.addWidget(self.name)
        for text, did in rows:
            self.look.addItem(text, did)
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        self.offers = len(rows) > 1
        for w in (self.look_title, self.look, self.note):
            lay.addWidget(w)
            w.setVisible(self.offers)
        lay.addStretch(1)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.button(QDialogButtonBox.Ok).setText(tr("dialog.ok"))
        self.buttons.button(QDialogButtonBox.Cancel).setText(tr("dialog.cancel"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        lay.addWidget(self.buttons)
        self.setup_size(win, "new_character")

    def values(self):
        """(the name, the design: None = nothing was offered)."""
        return self.name.text(), self.look.currentData() if self.offers else None


def ask(win):
    """(name, look); the name "" = closed. Tests: answer_text and answer_look (the text of a row)."""
    win.messages.append(win.tr("shell.new_name"))
    dlg = win.new_dialog = NewCharacter(win)
    if win.quiet:
        dlg.name.setText(getattr(win, "answer_text", ""))
        dlg.look.setCurrentIndex(max(0, dlg.look.findText(getattr(win, "answer_look", ""))))
        return dlg.values()
    dlg.name.setFocus()
    return dlg.values() if dlg.exec() else ("", None)
