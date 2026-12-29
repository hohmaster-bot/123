"""The buttons at the end of a window (package 95, point 8; the owner: a button names its action, never "OK"): THE one place that makes
them. word = the key of the action after "do.": save, add, create, choose ..."""
from PySide6.QtWidgets import QDialogButtonBox, QInputDialog, QMessageBox


def buttons(tr, word="save", accept=None, reject=None):
    """The action and "Cancel" as a QDialogButtonBox."""
    box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    box.button(QDialogButtonBox.Ok).setText(tr("do." + word))
    box.button(QDialogButtonBox.Cancel).setText(tr("dialog.cancel"))
    if accept is not None:
        box.accepted.connect(accept)
    if reject is not None:
        box.rejected.connect(reject)
    return box


def _asked(win, title, label, word):
    dlg = QInputDialog(win)
    dlg.setWindowTitle(title)
    dlg.setLabelText(label)
    dlg.setOkButtonText(win.tr("do." + word))
    dlg.setCancelButtonText(win.tr("dialog.cancel"))
    return dlg


def text(win, title, label, now="", word="save"):
    """A line of text; None = closed."""
    dlg = _asked(win, title, label, word)
    dlg.setInputMode(QInputDialog.TextInput)
    dlg.setTextValue(now)
    return dlg.textValue() if dlg.exec() else None


def number(win, title, label, now, lo, hi, word="apply"):
    dlg = _asked(win, title, label, word)
    dlg.setInputMode(QInputDialog.IntInput)
    dlg.setIntRange(lo, hi)
    dlg.setIntValue(now)
    return dlg.intValue() if dlg.exec() else None


def item(win, title, label, names, word="choose"):
    """One of a list of names; None = closed."""
    dlg = _asked(win, title, label, word)
    dlg.setComboBoxItems(list(names))
    dlg.setComboBoxEditable(False)
    return dlg.textValue() if dlg.exec() else None


def told(win, icon, title, words):
    """A message with one button that closes it."""
    box = QMessageBox(icon, title, words, QMessageBox.NoButton, win)
    box.addButton(win.tr("do.close"), QMessageBox.AcceptRole)
    box.exec()
