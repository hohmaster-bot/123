"""The "!" notes without the editor mode (package 39 P1, owner decision 6): View > "!" notes... opens the notes part
(wp/ui/notes_panel.py) alone in a small dialog (SizedDialog, id "notes"). The layout editor keeps its own notes part.
Every change is a settings command (note_add / note_edit / note_move / note_remove), as in the layout editor."""
from PySide6.QtWidgets import QDialog, QVBoxLayout

from wp.ui.dialog_size import SizedDialog
from wp.ui.notes_panel import NotesPanel


class NotesDialog(SizedDialog, QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.session = win, win.session
        lay = QVBoxLayout(self)
        self.notes = NotesPanel(self)
        lay.addWidget(self.notes)
        self.setWindowTitle(win.tr("notes.title"))
        self.notes.reload()
        self.setup_size(win, "notes")


def open_notes(win):
    dlg = NotesDialog(win)
    win.notes_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
