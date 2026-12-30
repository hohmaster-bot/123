"""The editor of the Lite pages (package 76 B): the pages (add, rename, move, remove, the key of each) and what the chosen page
shows: its panels in their order, the place and the size of each.

Opened from Settings > Lite, from the bar and the menu of Lite. Everything changes in the editor mode only, like the plates
themselves (owner, package 75): outside it the window shows the pages and offers to switch the mode on. Every change is a settings
command of wp/settings/lite.py (the design profile) or wp/settings/keys.py (the key). It is refreshed like the other own windows
(win.page_windows)."""
from PySide6.QtWidgets import (QDialog, QGridLayout, QHBoxLayout, QLabel, QListWidget, QPushButton, QSpinBox, QVBoxLayout,
                               QWidget)

from wp.app import key_table as kt
from wp.app import lite_data as ld
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.dialog_size import SizedDialog
from wp.ui.flow_layout import FlowLayout
from wp.ui.key_edit import KeyRow
from wp.ui.keys_box import fill

WINDOW = "lite_pages"
PAGE_KEYS = ("add", "rename", "left", "right", "remove")
PANEL_KEYS = ("up", "down", "take_off", "place_reset")
STEPS = {"left": -1, "right": 1, "up": -1, "down": 1}
BOXES = X, Y, W, H = ("x", "y", "w", "h")
MOST = 10000                           # px, the end of the number boxes


class PagesDialog(SizedDialog, QDialog):
    def __init__(self, win, pid=""):
        super().__init__(win)
        self.win, self.session, self.pid, self.kind, self._busy, self.key_row = win, win.session, pid, "", False, None
        lay = QVBoxLayout(self)
        self.note = self._label("muted")
        lay.addWidget(self.note)
        self.unlock = QPushButton()
        self.unlock.setObjectName("small")
        self.unlock.clicked.connect(lambda _=False: self.session.set_editor_mode(True))
        lay.addWidget(self.unlock)
        self.body = QWidget()
        sides = QHBoxLayout(self.body)
        sides.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.body, 1)
        self.buttons, self.titles = {}, {}
        left, right = QVBoxLayout(), QVBoxLayout()
        sides.addLayout(left, 1)
        sides.addLayout(right, 1)
        self.pages, self.panels = QListWidget(), QListWidget()
        for side, name, rows, keys, pick in ((left, "pages", self.pages, PAGE_KEYS, self.pick_page),
                                             (right, "panels", self.panels, PANEL_KEYS, self.pick_panel)):
            self.titles[name] = self._label("block_title")
            side.addWidget(self.titles[name])
            side.addWidget(rows, 1)
            rows.currentRowChanged.connect(pick)
            bar = FlowLayout()
            for k in keys:
                b = self.buttons[k] = cp.by_key(QPushButton(), k)
                b.clicked.connect(lambda _=False, k=k: self.press(k))
                bar.addWidget(b)
            side.addLayout(bar)
        self.keys = QGridLayout()
        left.addLayout(self.keys)
        row = QHBoxLayout()
        self.kinds, self.put = popups.Combo(), QPushButton()
        self.put.setObjectName("small")
        self.put.clicked.connect(lambda _=False: self.add_panel(self.kinds.currentData()))
        row.addWidget(self.kinds, 1)
        row.addWidget(self.put)
        right.addLayout(row)
        grid, self.boxes = QGridLayout(), {}
        for i, k in enumerate(BOXES):
            box = self.boxes[k] = QSpinBox()
            box.setRange(0, MOST)
            box.editingFinished.connect(self.place)
            self.titles[k] = QLabel()
            grid.addWidget(self.titles[k], 0, i)
            grid.addWidget(box, 1, i)
        right.addLayout(grid)
        self.place_note = self._label("muted")
        right.addWidget(self.place_note)
        self.message = self._label("message")
        lay.addWidget(self.message)
        self.reload()
        self.setup_size(win, WINDOW)

    def _label(self, name):
        lab = QLabel()
        lab.setObjectName(name)
        lab.setWordWrap(True)
        return lab

    # ------------------------------------------------------------ an own window of the program (win.page_windows)
    def retranslate(self, _tr):
        self.reload()

    def refresh(self, _session):
        self.reload()

    # ------------------------------------------------------------ show
    def page(self):
        rows = ld.pages(self.session)
        return next((p for p in rows if p["id"] == self.pid), rows[0])

    def pick_page(self, i):
        rows = ld.pages(self.session)
        if not self._busy and 0 <= i < len(rows):
            self.pid, self.kind = rows[i]["id"], ""
            self.reload()

    def pick_panel(self, i):
        if not self._busy and 0 <= i < len(self.page()["panels"]):
            self.kind = self.page()["panels"][i]
            self.reload()

    def _list(self, rows, texts, now):
        if [rows.item(i).text() for i in range(rows.count())] != texts:
            rows.clear()
            rows.addItems(texts)
        rows.setCurrentRow(now)

    def reload(self):
        tr, on, pages = self.win.tr, bool(self.session.editor_mode), ld.pages(self.session)
        page = self.page()
        self.pid, panels = page["id"], list(page["panels"])
        self.kind = self.kind if self.kind in panels else panels[0] if panels else ""
        self._busy = True
        try:
            self.setWindowTitle(tr("lite.pages.title"))
            self.note.setText(tr("lite.pages.note"))
            self.unlock.setText(tr("lite.pages.unlock"))
            self.unlock.setVisible(not on)
            for name, lab in self.titles.items():
                lab.setText(tr("lite.pages." + name, name=ld.page_name(tr, page)))
            for k, b in self.buttons.items():
                b.setText(tr("lite.pages.button." + k))
            at, kind = pages.index(page), panels.index(self.kind) if self.kind else -1
            self._list(self.pages, [ld.page_name(tr, p) for p in pages], at)
            self._list(self.panels, [ld.kind_name(tr, k) for k in panels], kind)
            for k, w in self.buttons.items():
                w.setEnabled(on)
            for k, can in (("left", at > 0), ("right", at < len(pages) - 1), ("remove", len(pages) > 1), ("up", kind > 0),
                           ("down", 0 <= kind < len(panels) - 1), ("take_off", kind >= 0),
                           ("place_reset", self.place_id() in self.places())):
                self.buttons[k].setEnabled(on and can)
            now = self.kinds.currentData()
            self.kinds.clear()
            for k in ld.KINDS:
                if k not in panels:
                    self.kinds.addItem(ld.kind_name(tr, k), k)
            self.kinds.setCurrentIndex(max(0, self.kinds.findData(now)))
            self.put.setText(tr("lite.pages.put"))
            self.place_note.setText(tr("lite.pages.place_note"))
            for w in (self.kinds, self.put):
                w.setEnabled(on and self.kinds.count() > 0)
            for name, v in zip(BOXES, self.places().get(self.place_id()) or self.shown_at()):
                self.boxes[name].setValue(int(v))
                self.boxes[name].setEnabled(on and bool(self.kind))
            self._key(on)
        finally:
            self._busy = False

    def _key(self, on):
        """The key of the chosen page: the same row as in the table of the keys."""
        action = kt.PAGE + self.pid
        if self.key_row is None or self.key_row.action != action:
            old, self.key_row = self.key_row, KeyRow(self.win, action)
            fill(self.keys, [self.key_row])
            if old is not None:
                old.deleteLater()
        self.key_row.show_state()
        if not on:
            for b in self.key_row.buttons.values():
                b.setEnabled(False)

    # ------------------------------------------------------------ the places
    def place_id(self):
        return ld.place(self.page(), self.kind) if self.kind else ""

    def places(self):
        return self.session.profile(ld.MODE).get("plates", {})

    def shown_at(self):
        """Where the program puts the panel by itself: known while Lite shows this page."""
        mode = self.win.lite_mode
        if mode is None or not mode.on or mode.lite.page()["id"] != self.pid or self.kind not in mode.lite.placed:
            return 0, 0, 0, 0
        x, y, w, _h = mode.lite.placed[self.kind].getRect()
        return x, y, w, 0

    def place(self):
        """The four numbers; a height of 0 = by the content; without a width the panel has no place of its own."""
        if self._busy or not self.kind or not self.session.editor_mode:
            return None
        rect = [int(self.boxes[k].value()) for k in BOXES]
        now = self.places().get(self.place_id())
        if not rect[BOXES.index(W)] or rect == list(now if now is not None else self.shown_at()):
            return None
        return self.run("lite_place", plate=self.place_id(), rect=rect)

    # ------------------------------------------------------------ the buttons
    def run(self, command, **params):
        r = self.win.session_settings(command, **params)
        self.reload()
        return r

    def add_panel(self, kind):
        return self.run("lite_panels", pid=self.pid, panels=list(self.page()["panels"]) + [kind]) if kind else None

    def press(self, key):
        page, tr = self.page(), self.win.tr
        if not self.session.editor_mode:
            return None
        if key in ("add", "rename"):
            name = self.win.ask_text(tr("lite.pages.title"), tr("lite.pages.name_ask"))
            if name is None or not name.strip():
                return None
            if key == "rename":
                return self.run("lite_page_rename", pid=self.pid, name=name)
            r = self.win.session_settings("lite_page_add", name=name)
            if r.ok:
                self.pid, self.kind = r.info["id"], ""
            self.reload()
            return r
        if key == "remove":
            return self.run("lite_page_remove", pid=self.pid)
        if key in ("left", "right"):
            return self.run("lite_page_move", pid=self.pid, step=STEPS[key])
        if key == "place_reset":
            return self.run("lite_place_reset", plate=self.place_id())
        if key == "take_off":
            return self.run("lite_panels", pid=self.pid, panels=[k for k in page["panels"] if k != self.kind])
        return self.run("lite_panels", pid=self.pid, panels=ld.moved(page["panels"], self.kind, STEPS[key]))


def open_pages(win, pid=""):
    """Open (or bring back) the editor on a page; tests (quiet) get it without showing it."""
    dlg = win.page_windows.get(WINDOW)
    if dlg is None:
        dlg = win.page_windows[WINDOW] = PagesDialog(win, pid)
    else:
        dlg.pid = pid or dlg.pid
        dlg.reload()
    if not win.quiet:
        dlg.show()
        dlg.raise_()
    return dlg
