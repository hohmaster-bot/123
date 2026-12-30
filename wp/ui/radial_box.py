"""Settings > quick access (package 79 D): the radial menus. The list of the menus (add, rename, delete, order, the
shipped ones again), the key of the chosen one (the row of the key table), where its items come from, the items of an own
list (the chooser of the quick panel; order; remove) and a picture of its circle. Settings commands only
(wp/settings/radial_menus.py); nothing here touches the character."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QFormLayout, QGridLayout, QHBoxLayout, QLabel, QListWidget,
                               QListWidgetItem, QPushButton, QSpinBox, QVBoxLayout, QWidget)

from wp.app import key_table as kt
from wp.app import quick_cells as qc
from wp.app import radial_data as rm
from wp.app import radial_ways as rw
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import popups
from wp.ui import radial_window
from wp.ui.flow_layout import FlowLayout
from wp.ui.key_edit import COLUMNS, KeyRow
from wp.ui.keys_box import fill
from wp.ui.quick_chooser import QuickChooser

SIZES = (70, 150)                      # % of the wheels (settings_schema.json radial_size)
LIST_ROWS = 6                          # rows a list shows before it scrolls
PREVIEW = 960                          # px at 100 %: the widest picture of the circle (more is scaled down)
MENU_BUTTONS = ("add", "rename", "delete", "up", "down", "add_shipped", "reset")
ITEM_BUTTONS = ("item_add", "item_remove", "item_up", "item_down")


class RadialBox(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.session, self._tr, self._busy, self.mid = win, None, None, False, ""
        self.rows, self.key_rows, self.chooser = (), {}, None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.note = self._label(lay, "muted")
        self.title = self._label(lay, "block_title")
        self.menus = QListWidget()
        self.menus.currentRowChanged.connect(self._chosen)
        lay.addWidget(self.menus)
        self.buttons = {}
        self._bar(lay, MENU_BUTTONS)
        self.key_grid = QGridLayout()
        self.key_grid.setColumnStretch(len(COLUMNS), 1)     # the buttons stay as wide as their words
        lay.addLayout(self.key_grid)
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        lay.addLayout(form)
        self.source_name, self.source = QLabel(), popups.Combo()
        for s in rm.SOURCES:
            self.source.addItem(s, s)
        self.source.activated.connect(lambda i: self.run("menu_source", mid=self.mid, source=self.source.itemData(i)))
        form.addRow(self.source_name, self.source)
        self.items_title = self._label(lay, "block_title")
        self.source_note = self._label(lay, "muted")
        self.items = QListWidget()
        self.items.currentRowChanged.connect(lambda _i: self._enable())
        lay.addWidget(self.items)
        self._bar(lay, ITEM_BUTTONS)
        self.repeat_box = QCheckBox()                  # package 87A M6b
        self.repeat_box.toggled.connect(lambda on: self.run("menu_repeat", mid=self.mid, on=on))
        lay.addWidget(self.repeat_box)
        self.size_name, self.size = QLabel(), QSpinBox()
        self.size.setRange(*SIZES)
        self.size.setSingleStep(10)
        self.size.setSuffix(" %")
        self.size.valueChanged.connect(lambda n: self.run("settings_set", key=radial_window.SIZE, value=n))
        sizes = QFormLayout()
        sizes.addRow(self.size_name, self.size)
        lay.addLayout(sizes)
        self.scroll_box = QCheckBox()                  # package 84: the outer circle
        self.scroll_box.toggled.connect(lambda on: self.run("menu_outer_scroll", on=on))
        lay.addWidget(self.scroll_box)
        self.out_title = self._label(lay, "block_title")
        self.out_box = QVBoxLayout()
        lay.addLayout(self.out_box)
        self.back_buttons = {}
        self.preview_title = self._label(lay, "block_title")
        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        lay.addWidget(self.preview)

    def _label(self, lay, name):
        lab = QLabel()
        lab.setObjectName(name)
        lab.setWordWrap(True)
        lay.addWidget(lab)
        return lab

    def _bar(self, lay, keys):
        flow = FlowLayout()
        for key in keys:
            b = self.buttons[key] = cp.by_key(QPushButton(), key)
            b.clicked.connect(lambda _=False, k=key: getattr(self, k)())
            flow.addWidget(b)
        lay.addLayout(flow)

    # ------------------------------------------------------------ the menus
    def run(self, command, **params):
        if self._busy:
            return None
        return self.win.session_settings(command, **params)

    def chosen(self):
        return next((m for m in self.rows if m["id"] == self.mid), None)

    def select(self, mid):
        self.mid = mid
        self._show()

    def _chosen(self, i):
        if not self._busy and 0 <= i < len(self.rows):
            self.select(self.rows[i]["id"])

    def add(self):
        name = self.win.ask_text(self._tr("menus.add"), self._tr("menus.name"))
        r = self.run("menu_add", name=name or self._tr("menus.new"))
        if r is not None and r.ok:
            self.select(r.info["id"])
        return r

    def rename(self):
        name = self.win.ask_text(self._tr("menus.rename"), self._tr("menus.name"))
        return self.run("menu_rename", mid=self.mid, name=name) if name else None

    def delete(self):
        m = self.chosen()
        if m is None or not self.win.ask(self._tr("menus.delete_ask", name=rm.menu_name(self._tr, m))):
            return None
        return self.run("menu_delete", mid=m["id"])

    def up(self):
        return self.run("menu_move", mid=self.mid, step=-1)

    def down(self):
        return self.run("menu_move", mid=self.mid, step=1)

    def add_shipped(self):
        return self.run("menus_add_shipped")

    def reset(self):
        return self.run("menus_reset") if self.win.ask(self._tr("menus.reset_ask")) else None

    # ------------------------------------------------------------ the items of an own list
    def item_add(self):
        dlg = self.chooser = QuickChooser(self.win, self.session, self._tr)
        dlg.accepted.connect(lambda: self._put(dlg.cell))
        if not self.win.quiet:
            dlg.open()
        return dlg

    def _put(self, cell):
        m = self.chosen()
        r = self.run("menu_items", mid=m["id"], items=m["items"] + [cell])
        self.items.setCurrentRow(self.items.count() - 1)
        return r

    def _changed(self, items, at):
        r = self.run("menu_items", mid=self.mid, items=items)
        self.items.setCurrentRow(at)
        return r

    def item_remove(self):
        i, items = self.items.currentRow(), list(self.chosen()["items"])
        if not 0 <= i < len(items):
            return None
        del items[i]
        return self._changed(items, min(i, len(items) - 1))

    def _move(self, step):
        i, items = self.items.currentRow(), list(self.chosen()["items"])
        j = i + step
        if not (0 <= i < len(items) and 0 <= j < len(items)):
            return None
        items[i], items[j] = items[j], items[i]
        return self._changed(items, j)

    def item_up(self):
        return self._move(-1)

    def item_down(self):
        return self._move(1)

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        self._tr = tr
        self._show()

    def refresh(self, session):
        self.session = session
        self._show()

    def _fit(self, box):
        """As high as its rows, at most LIST_ROWS; then it scrolls."""
        n = min(LIST_ROWS, max(1, box.count()))
        row = box.sizeHintForRow(0) if box.count() else box.fontMetrics().height()
        box.setFixedHeight(n * row + 2 * box.frameWidth())

    def _fill(self, box, names, at):
        box.blockSignals(True)
        box.clear()
        for name in names:
            box.addItem(QListWidgetItem(name))
        box.setCurrentRow(at)
        box.blockSignals(False)
        self._fit(box)

    def _key_row(self):
        action = kt.MENU + self.mid
        row = self.key_rows.get(action)
        if row is None:
            row = self.key_rows[action] = KeyRow(self.win, action)
        for other in self.key_rows.values():
            for w in other.widgets():
                w.setVisible(other is row)
        fill_rows = [row]
        if self.key_grid.indexOf(row.name) < 0:
            while self.key_grid.count():
                self.key_grid.takeAt(0)
            fill(self.key_grid, fill_rows)
        row.name.setVisible(True)
        row.key.setVisible(True)
        for b in row.buttons.values():
            b.setVisible(True)
        row.show_state()

    def _show(self):
        if self._tr is None or self.session is None:
            return
        tr, s = self._tr, self.session
        self._busy = True
        try:
            self.rows = rm.menus(s)
            if self.chosen() is None:
                self.mid = self.rows[0]["id"] if self.rows else ""
            self.note.setText(tr("menus.hint"))
            self.title.setText(tr("menus.title"))
            self.size_name.setText(tr("menus.size"))
            self.size.setValue(int(s.setting(radial_window.SIZE)))
            for key, b in self.buttons.items():
                b.setText(tr("menus.button." + key))
            names = [self._line(m) for m in self.rows]
            ids = [m["id"] for m in self.rows]
            self._fill(self.menus, names, ids.index(self.mid) if self.mid in ids else -1)
            m = self.chosen()
            for w in (self.repeat_box, self.source_name, self.source, self.items_title, self.items, self.preview_title, self.preview):
                w.setVisible(m is not None)
            if m is None:
                self.source_note.setText(tr("menus.none"))
                return
            self._key_row()
            self.source_name.setText(tr("menus.source"))
            for i in range(self.source.count()):
                self.source.setItemText(i, tr("menus.source." + self.source.itemData(i)))
            self.source.setCurrentIndex(rm.SOURCES.index(m["source"]) if m["source"] in rm.SOURCES else -1)
            self.repeat_box.setText(tr("menus.repeat"))
            self.repeat_box.setToolTip(tr("menus.repeat_tip"))
            self.repeat_box.setChecked(rm.repeats(m))
            self._outer(tr, s)
            self.items_title.setText(tr("menus.items"))
            self._show_items(m)
            self.preview_title.setText(tr("menus.preview"))
            scale = asc.number(s)
            self.preview.setPixmap(radial_window.preview(self.win, m, int(PREVIEW * scale)))
        finally:
            self._busy = False
        self._enable()

    def _outer(self, tr, s):
        """The outer circle: do its pages turn, and the cells taken out of it, each with "Return"."""
        self.scroll_box.setText(tr("menus.outer_scroll"))
        self.scroll_box.setChecked(rw.scrolls(s))
        gone = rw.taken_out(s)
        self.out_title.setText(tr("menus.outer_off"))
        self.out_title.setVisible(bool(gone))
        while self.out_box.count():
            line = self.out_box.takeAt(0).layout()
            while line is not None and line.count():
                w = line.takeAt(0).widget()
                if w is not None:
                    w.hide()
                    w.deleteLater()
        self.back_buttons = {}
        for key, name in gone:
            line = QHBoxLayout()
            label = QLabel(name)
            back = cp.by_key(QPushButton(tr("menus.outer_back")), "add")
            back.clicked.connect(lambda _=False, k=key: self.run("menu_outer_back", key=k))
            line.addWidget(label)
            line.addWidget(back)
            line.addStretch(1)
            self.out_box.addLayout(line)
            self.back_buttons[key] = back

    def _line(self, m):
        """One menu of the list: its name and key; "empty" when this character has nothing for it (it takes no key then);
        a standard key that another menu has is named (package 81)."""
        tr, s, action = self._tr, self.session, kt.MENU + m["id"]
        out = rm.menu_name(tr, m) + " \u2013 " + (kt.key_of(s, action) or tr("keys.none"))
        if not rm.has_items(s, m):
            out += " (%s)" % tr("menus.empty")
        other = kt.taken_by(s, action)
        if other:
            out += " (%s)" % tr("menus.key_taken", taken=kt.default_of(action), name=kt.name(s, tr, other))
        return out

    def _show_items(self, m):
        tr, s = self._tr, self.session
        lang = s.setting("language")
        at = self.items.currentRow()
        if m["source"] == rm.LIST:
            names = [qc.state(s, tr, lang, c).name for c in m["items"]]
            text = tr("menus.items_empty") if not names else ""
            if len(names) > rm.PAGE_ITEMS:
                text = tr("menus.items_many", n=rm.PAGE_ITEMS)
        elif m["source"] not in rm.SOURCES:
            names, text = [], tr("quick.unknown")
        else:
            names = [c["name"] for c in rm.items(s, tr, m)]
            text = tr("menus.items_auto." + m["source"])
        self._fill(self.items, names, min(max(at, 0), len(names) - 1))
        self.source_note.setText(text)
        self.source_note.setVisible(bool(text))

    def _enable(self):
        m = self.chosen()
        ids = [x["id"] for x in self.rows]
        at = ids.index(self.mid) if m else -1
        own = m is not None and m["source"] == rm.LIST
        i, n = self.items.currentRow(), self.items.count()
        for key, on in (("rename", m is not None), ("delete", m is not None), ("up", at > 0),
                        ("down", 0 <= at < len(ids) - 1), ("item_add", own), ("item_remove", own and 0 <= i < n),
                        ("item_up", own and i > 0), ("item_down", own and 0 <= i < n - 1),
                        ("add_shipped", bool(rm.missing(list(self.rows))))):
            cp.grey(self.buttons[key], on, "no_menu_row")
        for key in ITEM_BUTTONS:
            self.buttons[key].setVisible(own)
