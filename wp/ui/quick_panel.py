"""The quick access panel (package 74, UI/DESIGN_SYSTEM.md 10.4 "like in an MMO"): one widget, a row (or several) of cells
(quick_cell.py); the main window shows it through quick_block.py, the Lite mode will show the same one (stage 6).

An empty cell opens the chooser (quick_chooser.py); a filled one runs what it holds through the existing ways
(quick_run.py); the right button: change, picture, move, clear. What a cell holds and shows: wp/app/quick_cells.py.
Keys: 1..0 = the first row, Ctrl+1..0 = the second one, while the window has the focus and no text is being typed. The
size changes only in the editor mode: the edges (drag) and the gear are there only then.

host = the owner: .win, .run(command, **params) (runs and shows the result), .show_result(r), .say(text)."""
from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QKeySequence, QPainter, QShortcut
from PySide6.QtWidgets import (QAbstractSpinBox, QApplication, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel,
                               QLineEdit, QMenu, QPlainTextEdit, QSpinBox, QTextEdit, QToolTip, QVBoxLayout, QWidget)

from wp.app import quick_card as qcard
from wp.app import quick_cells as qc
from wp.ui import hover_card as hc
from wp.ui import ns_card
from wp.ui import roll_copy as rc
from wp.ui import quick_drag
from wp.ui import quick_run
from wp.ui import slot_icons as si
from wp.ui.dialog_size import SizedDialog
from wp.ui.quick_cell import QuickCell

HANDLE = 24                            # px at 100 %: an edge to drag (the least press target)
SMALL = 40                             # px at 100 %: the cell of a small window (12.3)
GRIP, GRIP_LINES = 2, 3
RIGHT, BOTTOM = "right", "bottom"
TYPING = (QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox)
IMAGES = "PNG, JPG, SVG (*.png *.jpg *.jpeg *.webp *.svg)"


def typing():
    """Is a text field active? Then a digit is a digit."""
    w = QApplication.focusWidget()
    return isinstance(w, TYPING) or isinstance(w, QComboBox) and w.isEditable()


def store_picture(win, cell, path):
    """The own picture of what a cell holds: the image registry; a technique shows it in every list and wheel."""
    r = win.session_settings("image_add", source=path, name=cell["name"] or cell["id"], kind="icon",
                             user_folder=win.session.user_dir)
    if r is None or not r.ok:
        return r
    return win.session_settings("image_set_for", target_kind=qc.CELL, target_id=qc.picture_id(cell), image_id=r.info["id"])


class Edge(QWidget):
    """The edge of the panel in the editor mode: drag it to change the number of columns (right) or rows (bottom)."""
    moved, dropped = Signal(int), Signal()

    def __init__(self, parent, side):
        super().__init__(parent)
        self.side, self.at, self.color = side, None, QColor("#808080")
        self.setCursor(Qt.SizeHorCursor if side == RIGHT else Qt.SizeVerCursor)

    def _pos(self, event):
        g = event.globalPosition()
        return int(g.x() if self.side == RIGHT else g.y())

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.at = self._pos(event)

    def mouseMoveEvent(self, event):
        if self.at is not None:
            self.moved.emit(self._pos(event) - self.at)

    def mouseReleaseEvent(self, event):
        if self.at is not None:
            self.at = None
            self.dropped.emit()

    def paintEvent(self, event):
        p = QPainter(self)
        w, h = self.width(), self.height()
        for k in range(GRIP_LINES):
            d = (k - GRIP_LINES // 2) * (GRIP + GRIP)
            if self.side == RIGHT:
                p.fillRect(w // 2 + d, h // 4, GRIP, h // 2, self.color)
            else:
                p.fillRect(w // 4, h // 2 + d, w // 2, GRIP, self.color)
        p.end()


class QuickPanel(QWidget):
    def __init__(self, host, parent=None):
        super().__init__(parent)
        self.host, self.session, self._tr, self.lang = host, None, None, ""
        self.cells, self.data = [], {"cells": 0, "columns": 1, "rows": 0, "layout": ()}
        self.side, self.gap, self.colors, self.scale = HANDLE + HANDLE, 4, {}, 1.0
        self.editing, self.preview, self.started, self.menu, self.dialog = False, None, None, None, None
        self.hint_text = ""
        self.columns, self.box, self.shown_rows = 0, None, 0      # package 94: a fixed row of oblong cells, how many rows are open
        self.edges = {s: Edge(self, s) for s in (RIGHT, BOTTOM)}
        for s, e in self.edges.items():
            e.moved.connect(lambda d, s=s: self.drag(s, d))
            e.dropped.connect(self.drop)
            e.hide()
        self.keys = {}
        for seq in list(qc.KEYS) + [qc.SECOND + k for k in qc.KEYS]:
            sc = self.keys[seq] = QShortcut(QKeySequence(seq), self)
            sc.setAutoRepeat(False)
            sc.activated.connect(lambda q=seq: self.key(q))

    def tr(self, key, **params):
        return self._tr(key, **params) if self._tr else key

    # ------------------------------------------------------------ the size
    def tail(self):
        """The place of an edge (the editor mode only)."""
        return int(HANDLE * self.scale) if self.editing else 0

    def fit(self, room, side):
        """How many cells of this size stand in a row of this width."""
        return int((room - self.tail() + self.gap) // (side + self.gap))

    def cell_side(self, room):
        """The size of a cell; the small one when only with it the whole row fits."""
        if self.box:
            return self.box[0]
        want = (self.preview or (0, self.data["columns"]))[1]
        small = min(self.side, int(SMALL * self.scale))
        return small if self.fit(room, self.side) < want <= self.fit(room, small) else self.side

    def shape(self, room):
        """(cells, columns that fit this width, rows)."""
        n, want = self.preview or (self.data["cells"], self.data["columns"])
        if self.columns:
            return n, self.columns, -(-n // self.columns)
        cols = max(1, min(want, self.fit(room, self.cell_side(room))))
        return n, cols, (n + cols - 1) // cols

    def height_for(self, room, rows=0):
        rows = rows or self.shown_rows or self.shape(room)[2]
        if self.box:
            return rows * (self.box[1] + self.gap) - self.gap
        return rows * (self.cell_side(room) + self.gap) - self.gap + self.tail()

    def place(self):
        n, cols, rows = self.shape(self.width())
        side, tail = self.cell_side(self.width()), self.tail()
        if self.box:                           # ten equal cells over the width there is
            return self._oblong(n, cols)
        step = side + self.gap
        left = max(0, (self.width() - tail - cols * step + self.gap) // 2)
        for i, c in enumerate(self.cells):
            c.setGeometry(left + i % cols * step, i // cols * step, side, side)
            c.setVisible(i < n)
        w, h = cols * step - self.gap, rows * step - self.gap
        self.edges[RIGHT].setGeometry(left + w, 0, tail, h)
        self.edges[BOTTOM].setGeometry(left, h, w, tail)
        for e in self.edges.values():
            e.setVisible(self.editing)
        self.setMinimumHeight(self.height_for(self.width()))

    def _oblong(self, n, cols):
        w, h = self.box
        w = min(w, (self.width() + self.gap) // cols - self.gap)
        for i, c in enumerate(self.cells):
            c.setGeometry(i % cols * (w + self.gap), i // cols * (h + self.gap), w, h)
            c.setVisible(i < n and i // cols < (self.shown_rows or n))
        for e in self.edges.values():
            e.hide()
        self.setMinimumHeight(self.height_for(self.width()))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.place()

    # ------------------------------------------------------------ show
    def _have(self, n):
        while len(self.cells) < n:
            i, c = len(self.cells), QuickCell(self)
            c.clicked.connect(lambda _=False, i=i: self.press(i))
            c.customContextMenuRequested.connect(lambda at, i=i: self.open_menu(i, at))
            c.dropped = lambda cell, i=i: quick_drag.put(self.host.win, cell, i)
            c.set_look(self.colors, self.scale)
            c.show_cell(self.tr, {}, None, "")
            self.cells.append(c)

    def show_data(self, session, tr, lang, colors, scale, side, gap, editing=False):
        self.session, self._tr, self.lang, self.editing = session, tr, lang, bool(editing)
        self.colors, self.scale, self.side, self.gap = colors, scale, int(side), int(gap)
        self.data = qc.view(session)
        if self.columns:
            kept = qc.full(session)                # the first row is always whole
            n = max(self.columns, self.data["cells"])
            self.data = dict(self.data, cells=n, columns=self.columns, layout=tuple((kept + [{}] * n)[:n]))
        self._have(self.data["cells"])
        for s, e in self.edges.items():
            e.color = QColor(colors.get("accent", "#808080"))
            e.setToolTip(tr("quick.edge_" + s))
        for i, cell in enumerate(self.data["layout"]):
            self.cells[i].set_look(colors, scale)
            hc.attach(self.cells[i], qcard.of(session, tr, cell, qc.hotkey(i, self.data["columns"])), sides=hc.UNDER)
            self.cells[i].show_cell(tr, cell, qc.state(session, tr, lang, cell), qc.hotkey(i, self.data["columns"]))
        self.place()

    # ------------------------------------------------------------ the size by hand (the editor mode)
    def save(self, **fields):
        return quick_drag.keep(self.host.win, fields)      # package 87B: one step of the undo

    def drag(self, side, moved):
        """The edge moved by so many px: the new number of columns / rows, shown at once and saved when it is dropped."""
        if not self.editing:
            return None
        if self.started is None:
            self.started = self.shape(self.width())[1:]
            self.step = self.cell_side(self.width()) + self.gap
        cols, rows = self.started
        by = round(moved / self.step)
        lo, hi = qc.limits()
        if side == RIGHT:
            fit = self.fit(self.width(), min(self.side, int(SMALL * self.scale)))
            cols = max((lo + rows - 1) // rows, min(hi // rows, fit, cols + by))
        else:
            rows = max((lo + cols - 1) // cols, min(hi // cols, rows + by))
        self.preview = (cols * rows, cols)
        self._have(cols * rows)
        self.place()
        return self.preview

    def drop(self):
        got, self.preview, self.started = self.preview, None, None
        if got is None or got == (self.data["cells"], self.data["columns"]):
            self.place()
            return None
        return self.save(**qc.size_fields(self.session, *got))

    def open_size(self):
        """The gear: the number of cells and of rows."""
        if not self.editing:
            return None
        dlg = self.dialog = SizeDialog(self.host.win, self._tr, self.data["cells"], self.data["rows"])
        dlg.accepted.connect(lambda: self.save(**qc.size_fields(self.session, *dlg.values())))
        if not self.host.win.quiet:
            dlg.open()
        return dlg

    # ------------------------------------------------------------ the cells by hand
    def open_chooser(self, i):
        from wp.ui.quick_chooser import QuickChooser
        dlg = self.dialog = QuickChooser(self.host.win, self.session, self._tr, self.data["layout"][i])
        dlg.accepted.connect(lambda: self.put(i, dlg.cell))
        if not self.host.win.quiet:
            dlg.open()
        return dlg

    def put(self, i, cell):
        return self.save(**{qc.LAYOUT: qc.with_cell(self.session, i, cell)})

    def clear(self, i):
        return self.put(i, {})

    def move(self, i, j):
        """The two cells change places."""
        return self.save(**{qc.LAYOUT: qc.swapped(self.session, i, j)})

    def set_picture(self, i):
        """The own picture of what the cell holds (the image registry, as for a status or an item)."""
        win, cell = self.host.win, self.data["layout"][i]
        path = win.ask_path(self.tr("quick.menu.picture"), kinds=IMAGES)
        if not path:
            return None
        if cell["kind"] == qc.SPELL:            # package 84: it goes to the spell
            from wp.ui import spell_picture
            return spell_picture.store(win, cell["id"], cell["name"], path)
        return store_picture(win, cell, path)

    def open_menu(self, i, at=QPoint()):
        """The right button: {key: action}; an empty cell has only "choose"."""
        menu, acts, tr = QMenu(self), {}, self.tr
        menu.setAttribute(Qt.WA_DeleteOnClose)

        def add(key, slot, where=menu, text=""):
            acts[key] = where.addAction(text or tr("quick.menu." + key))
            acts[key].triggered.connect(lambda _=False: slot())

        if not self.data["layout"][i]:
            add("choose", lambda: self.open_chooser(i))
        else:
            add("change", lambda: self.open_chooser(i))
            add("picture", lambda: self.set_picture(i))
            sub = menu.addMenu(tr("quick.menu.move"))
            for j, c in enumerate(self.data["layout"]):
                if j != i:
                    name = tr("quick.menu.place", n=j + 1)
                    add("move:%d" % j, lambda j=j: self.move(i, j), sub, name + (" (%s)" % c["name"] if c else ""))
            add("clear", lambda: self.clear(i))
            for key, text, slot, may in rc.cell_extras(self.host.win, self.host.run, self.data["layout"][i]):
                add(key, slot, text=text)
                acts[key].setEnabled(may)
        self.menu = menu
        if not self.host.win.quiet:
            ns_card.popup(self.host.win, self.cells[i], self.data["layout"][i].get("name", ""), menu, at)
        return acts

    # ------------------------------------------------------------ a press
    def key(self, seq):
        """A hotkey: the cell of this key; nothing while a text is being typed."""
        if typing():
            return None
        i = next((i for i in range(self.data["cells"]) if qc.hotkey(i, self.data["columns"]) == seq), None)
        return None if i is None or not self.data["layout"][i] else self.press(i)

    def press(self, i):
        cell = self.data["layout"][i] if i < len(self.data["layout"]) else {}
        return quick_run.press(self, i, cell) if cell else self.open_chooser(i)

    def show_hint(self, i):
        """The bonus and its parts beside the cell; the roll is outside the program."""
        cell, st = self.data["layout"][i], self.cells[i].state
        lines = [qc.hover(self._tr, cell, st)] + ([self.tr("quick.roll")] if cell["kind"] == qc.SKILL else [])
        self.hint_text = qc.NL.join(lines)
        self.host.win.messages.append(self.hint_text)
        if not self.host.win.quiet:
            QToolTip.showText(self.cells[i].mapToGlobal(QPoint(0, self.cells[i].height())), self.hint_text, self.cells[i])
        return self.hint_text


def gear_icon(color, size):
    return QIcon(si.path_pixmap(qc.DATA["gear"], color, size))


class SizeDialog(SizedDialog, QDialog):
    def __init__(self, win, tr, cells, rows):
        super().__init__(win)
        self.setWindowTitle(tr("quick.size_title"))
        lay, form = QVBoxLayout(self), QFormLayout()
        lo, hi = qc.limits()
        self.count, self.rows = QSpinBox(), QSpinBox()
        self.count.setRange(lo, hi)
        self.count.setValue(cells)
        self.rows.setRange(1, cells)
        self.rows.setValue(rows)
        self.count.valueChanged.connect(self.rows.setMaximum)
        form.addRow(tr("quick.size_cells"), self.count)
        form.addRow(tr("quick.size_rows"), self.rows)
        lay.addLayout(form)
        note = QLabel(tr("quick.size_note", lo=lo, hi=hi))
        note.setObjectName("muted")
        note.setWordWrap(True)
        lay.addWidget(note)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.button(QDialogButtonBox.Ok).setText(tr("dialog.ok"))
        self.buttons.button(QDialogButtonBox.Cancel).setText(tr("dialog.cancel"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        lay.addWidget(self.buttons)
        self.setup_size(win, "quick_size")

    def values(self):
        """(cells, columns)."""
        return self.count.value(), qc.columns_for(self.count.value(), self.rows.value())
