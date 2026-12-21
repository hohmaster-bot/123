"""The design profiles (package 75 A; wp/settings/designs.py): View > "Design profiles...", the same button in Settings.

The list = every design of the program and the characters that use it; the mark stands at the one of the open character.
"Choose": the open character uses it from now on; "Copy...": a saved copy; "Rename...", "Delete" (refused while somebody
uses it); "Load from it": the chosen design is COPIED over the design of the open character. load(win): the same from the menu,
"Load the profile of a character...": another character or a saved design is picked. Never the things of a character. Every
change is a settings command."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QInputDialog, QLabel, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout

from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui.dialog_size import SizedDialog
from wp.ui.flow_layout import FlowLayout

ROLE = Qt.UserRole
KEYS = ("choose", "load", "copy", "rename", "delete")


def ask_name(win, text, now=""):
    """The name of a design; tests set win.answer_text."""
    if win.quiet:
        return getattr(win, "answer_text", "")
    name, ok = QInputDialog.getText(win, win.tr("designs.title"), text, text=now)
    return name if ok else ""


def sources(win):
    """((the text, the parameters of design_load), ...): the other characters, then the saved designs."""
    view = win.session.designs_view()
    return tuple((n, {"character": n}) for n in view["others"]) + tuple(
        (win.tr("designs.saved", name=name), {"did": did}) for did, name, live, users in view["designs"]
        if not users and not live)


def load(win):
    """The design of another character or a saved one over the design of the open character (the question says so)."""
    tr, rows = win.tr, dict(sources(win))
    if win.session.character is None or not rows:
        win.info(tr("menu.design_load"), tr("designs.nobody" if win.session.character is not None else "reason.no_character"))
        return None
    if win.quiet:
        name, ok = getattr(win, "answer_choice", ""), True
    else:
        name, ok = QInputDialog.getItem(win, tr("menu.design_load"), tr("designs.load_ask"), list(rows), 0, False)
    if not ok or name not in rows:
        return None
    return take(win, name, **rows[name])


def take(win, name, **params):
    r = win.session_settings("design_load", **params)
    if r.ok:
        win.status(win.tr("designs.loaded", name=name))
    return r


class DesignDialog(SizedDialog, QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.session = win, win.session
        lay = QVBoxLayout(self)
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        self.list = QListWidget()
        self.list.currentRowChanged.connect(lambda _i: self._enable())
        lay.addWidget(self.list, 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        bar, self.buttons = FlowLayout(), {}
        for key in KEYS:
            b = self.buttons[key] = cp.by_key(QPushButton(), key)
            b.clicked.connect(lambda _=False, k=key: self.press(k))
            bar.addWidget(b)
        lay.addLayout(bar)
        self.reload()
        self.setup_size(win, "designs")

    # ------------------------------------------------------------ show
    def reload(self):
        tr, now = self.win.tr, self.did()
        view = self.session.designs_view()
        self.rows = view["designs"]
        self.setWindowTitle(tr("designs.title"))
        self.note.setText(tr("designs.note"))
        self.list.clear()
        for did, name, live, users in self.rows:
            who = tr("designs.used", who=", ".join(users)) if users else tr("designs.unused")
            it = QListWidgetItem(tr("designs.row_live" if live else "designs.row", name=name, who=who))
            it.setData(ROLE, did)
            self.list.addItem(it)
        at = next((i for i, r in enumerate(self.rows) if r[0] == now), None)
        if at is None:
            at = next((i for i, r in enumerate(self.rows) if r[2]), 0)
        self.list.setCurrentRow(at)
        for key, b in self.buttons.items():
            b.setText(tr("designs.button." + key))
            b.setToolTip(tr("designs.tip." + key))
        self._enable()

    def did(self):
        it = self.list.currentItem()
        return it.data(ROLE) if it is not None else ""

    def _enable(self):
        row = next((r for r in self.rows if r[0] == self.did()), None)
        opened = self.session.character is not None
        self.buttons["choose"].setEnabled(row is not None and opened and not row[2])
        self.buttons["load"].setEnabled(row is not None and opened and not row[2])
        for key in ("copy", "rename", "delete"):
            self.buttons[key].setEnabled(row is not None)

    # ------------------------------------------------------------ the buttons
    def press(self, key):
        did, tr, win = self.did(), self.win.tr, self.win
        name = next((r[1] for r in self.rows if r[0] == did), "")
        params = {"did": did}
        if key == "load":
            r = take(win, name, did=did)
            self.reload()
            return r
        if key in ("copy", "rename"):
            params["name"] = ask_name(win, tr("designs.name_ask"), name)
            if not params["name"]:
                return None
        r = self.session.settings("design_" + key, **params)
        cp.say(self.message, "" if r.ok else i18n.text_for(r, win.lang()), "" if r.ok else cp.ERROR)
        self.reload()
        return r


def open_designs(win):
    dlg = win.designs_dialog = DesignDialog(win)
    if not win.quiet:
        dlg.open()
    return dlg
