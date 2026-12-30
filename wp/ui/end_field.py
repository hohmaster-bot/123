"""The ONE field "when it ends" of a status (package 72 D, owner 2026-12-17): a number of rounds typed in, or one of the
ends picked from the same list (by hand = the default, the end of combat, the short rest, the long rest).

EndField: an editable list; value() = "5" or the id of an end (wp/app/status_end.py turns it into the stored fields).
EndDialog / ask_end(win, name, ...): the small question where a status starts without the form; returns the stored
fields {"duration", "full_ticks"} or None when closed; tests (quiet) set win.answer_end ("" = by hand).
"""
from PySide6.QtWidgets import QComboBox, QDialog, QHBoxLayout, QLabel, QVBoxLayout

from wp.app import status_end as se
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.ns_button import Word
from wp.ui.dialog_size import SizedDialog


class EndField(popups.Combo):
    def __init__(self, tr, duration=se.BY_HAND, full_ticks=0):
        super().__init__()
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.NoInsert)
        for end in se.picks(duration, full_ticks):
            self.addItem(tr(se.KEY + end), end)
        self.lineEdit().setPlaceholderText(tr("status_end.hint"))
        self.setToolTip(tr("status_end.tip"))
        self.set_value(se.text_of(duration, full_ticks))

    def set_value(self, raw):
        i = self.findData(raw)
        if i >= 0:
            self.setCurrentIndex(i)
        else:
            self.setCurrentIndex(-1)
            self.setEditText(str(raw))

    def value(self):
        """The id of the picked end, else what is typed ("" = nothing chosen = by hand)."""
        text = self.currentText().strip()
        i = next((i for i in range(self.count()) if self.itemText(i) == text), -1)
        return self.itemData(i) if i >= 0 else text

    def stored(self):
        """{"duration", "full_ticks"}; EndError for a text that is neither."""
        duration, n = se.parse(self.value())
        return {"duration": duration, "full_ticks": n}


class EndDialog(SizedDialog, QDialog):
    def __init__(self, win, name, duration=se.BY_HAND, full_ticks=0):
        super().__init__(win)
        self.win, self.result_ = win, None
        tr = win.tr
        self.setWindowTitle(name)
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr("status_end.ask", name=name)))
        self.end = EndField(tr, duration, full_ticks)
        lay.addWidget(self.end)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        bar = QHBoxLayout()
        bar.addStretch(1)
        self.ok = Word(tr("status_end.start"), "apply")
        self.cancel = Word(tr("form.cancel"))
        self.ok.clicked.connect(self.take)
        self.cancel.clicked.connect(self.reject)
        bar.addWidget(self.ok)
        bar.addWidget(self.cancel)
        lay.addLayout(bar)
        self.setup_size(win, "status_end")

    def take(self):
        try:
            self.result_ = self.end.stored()
        except se.EndError as e:
            cp.say(self.message, self.win.tr("status_end.bad", raw=e.raw), cp.ERROR)
            return False
        self.accept()
        return True


def ask_end(win, name, duration=se.BY_HAND, full_ticks=0):
    if win is None:
        return None
    dlg = win.end_dialog = EndDialog(win, name, duration, full_ticks)
    if win.quiet:
        answer = getattr(win, "answer_end", None)
        if answer is not None:
            dlg.end.set_value(answer)
        return dlg.result_ if dlg.take() else None
    dlg.exec()
    return dlg.result_


def params(stored):
    """The parameters of apply_status / spell_status for the stored fields."""
    return {"ticks": stored["full_ticks"]} if stored["full_ticks"] else {"end": stored["duration"]}
