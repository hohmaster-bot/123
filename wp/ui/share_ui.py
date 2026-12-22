"""Package 78 (gear.md "Item codes / sharing"): the windows of a code. copy(): the code to the clipboard (a long one
may not fit into one chat message: "Save to a file"). paste(): a field for the code (or a file of it), then the entry
goes into the own catalog; an item is offered to be put into the bag. Non-blocking tests (window.quiet): the dialogs
are built and answered from window.answer_text / answer_code_file."""
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout

from wp.app import limits
from wp.app import sharing
from wp.app import ui_data
from wp.ui.dialog_size import SizedDialog

FILES = "Text (*.txt);;All (*)"


def _label(text):
    lab = QLabel(text)
    lab.setWordWrap(True)
    return lab


class PasteDialog(SizedDialog, QDialog):
    """The code: typed or pasted (a long one too), or read from a file."""

    LEAST = (520, 320)

    def __init__(self, win):
        super().__init__(win)
        tr = win.tr
        self.win = win
        self.setWindowTitle(tr("tabs_page.catalogs.paste_code"))
        lay = QVBoxLayout(self)
        lay.addWidget(_label(tr("tabs_page.catalogs.paste_label")))
        self.text = QPlainTextEdit()
        lay.addWidget(self.text, 1)
        row = QHBoxLayout()
        self.file_button = QPushButton(tr("share.from_file"))
        self.file_button.clicked.connect(lambda _=False: self.from_file())
        row.addWidget(self.file_button)
        row.addStretch(1)
        self.ok_button, self.cancel_button = QPushButton(tr("dialog.ok")), QPushButton(tr("dialog.cancel"))
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        row.addWidget(self.ok_button)
        row.addWidget(self.cancel_button)
        lay.addLayout(row)
        self.setup_size(win, "share_paste")

    def from_file(self):
        path = self.win.ask_path(self.win.tr("share.from_file"), kinds=FILES)
        if not path:
            return
        text = sharing.read_code_file(path)
        if not text:
            self.win.message(self.win.tr("share.file_unreadable", path=path))
        else:
            self.text.setPlainText(text)


def ask_code(win):
    """The text the player pasted ("" = cancelled)."""
    dlg = PasteDialog(win)
    win.code_dialog = dlg
    if win.quiet:
        dlg.text.setPlainText(getattr(win, "answer_text", ""))
        if getattr(win, "answer_code_file", False):
            dlg.from_file()
        return dlg.text.toPlainText()
    return dlg.text.toPlainText() if dlg.exec() else ""


class LongCodeDialog(SizedDialog, QDialog):
    """A code too long for one chat message: the warning and "Save to a file"."""

    def __init__(self, win, text, code):
        super().__init__(win)
        tr = win.tr
        self.win, self.code = win, code
        self.setWindowTitle(tr("menu.catalog"))
        lay = QVBoxLayout(self)
        self.label = _label(text)
        lay.addWidget(self.label)
        row = QHBoxLayout()
        self.save_button = QPushButton(tr("share.save_file"))
        self.save_button.clicked.connect(lambda _=False: self.save())
        row.addWidget(self.save_button)
        row.addStretch(1)
        self.close_button = QPushButton(tr("dialog.ok"))
        self.close_button.clicked.connect(self.accept)
        row.addWidget(self.close_button)
        lay.addLayout(row)
        self.setup_size(win, "share_long")

    def save(self):
        path = self.win.ask_path(self.win.tr("share.save_file"), save=True, kinds=FILES)
        if not path:
            return
        key = "share.saved" if sharing.save_code(path, self.code) else "share.not_saved"
        self.win.message(self.win.tr(key, path=path))


def copy(win, code, name):
    """The code to the clipboard and a message; None when there is no code (the entry is gone)."""
    if not code or win is None:
        return None
    QGuiApplication.clipboard().setText(code)
    text = win.tr("tabs_page.catalogs.code_copied", name=name)
    if len(code) <= limits.get("code_chat_chars"):
        win.info(win.tr("menu.catalog"), text + "\n" + code)
        return code
    dlg = LongCodeDialog(win, win.tr("share.long", name=name, n=len(code)), code)
    win.code_dialog = dlg
    win.messages.append(dlg.label.text())
    if not win.quiet:
        dlg.open()
    return code


def copy_item(win, session, item):
    return copy(win, sharing.item_code(session, item.iid), item.name)


def along_text(tr, along):
    """"Came along with it: ..." of the linked entries an import added ("" = none)."""
    words = []
    for kind, name in along:
        key = "share.kind." + kind
        words.append(tr(key, name=name) if tr(key) != key else tr("share.kind.other", kind=tr("catalog.kind." + kind),
                                                                  name=name))
    return tr("share.along", list=", ".join(words)) if words else ""


def paste(win, session, run):
    """Ask for a code, add it to the own catalog; an item is offered to be put into the bag (run = the command runner
    of the page, so warnings are shown)."""
    from wp.app import catalog_files as cf
    text = ask_code(win)
    if not text.strip():
        return None
    r = cf.import_code(session, text)
    if not r.ok:
        win.refusal(r)
        return r
    tr, info = win.tr, r.info
    along = along_text(tr, info["along"])
    if info["kind"] in sharing.ITEM_KINDS and session.character is not None:
        question = "\n".join(x for x in (tr("share.put_ask", name=info["name"]), along) if x)
        if win.ask(question):
            params = ui_data.take_params(session, info["kind"], info["id"])
            if params is not None:
                run("catalog_add", **params)
    else:
        done = tr("tabs_page.catalogs.code_imported", name=info["name"], kind=tr("catalog.kind." + info["kind"]))
        win.info(tr("menu.catalog"), "\n".join(x for x in (done, along) if x))
    return r
