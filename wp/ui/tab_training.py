"""The Training tab (package 35 P4; package 37 P1.2, owner decision 2): the summary (training points, level, base
slots, reactions, comfort, attention), package 41 P5: the purchases row (wp/ui/purchase_bar.py), the item qualifications (buy_item_qualification) and the CATALOG TRAININGS
(kind trainings: name, module, price per unit, units bought, limit; Buy N units = buy_training; package 52: a name
search box, the qualifications are catalog trainings). Locked trainings are
hidden until "show locked" is ticked; then they show the reason ("needs the ability Magic body"). A training's hover
shows its links (held by / holds). Every change is a Session command (D25).
"""
from PySide6.QtCore import QRect, Qt, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QBoxLayout, QCheckBox, QHeaderView, QLabel, QLineEdit, QPushButton, QSpinBox,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from wp.app import ui_data
from wp.ui import components as cp
from wp.ui import tab_logic as tl
from wp.ui.tab_pages import REMOVE, Page, fit_height
from wp.ui.flow_layout import FlowLayout, fill_width, fit_columns
from wp.ui.shell_data import SHELL

CAT_COLS = ("name", "module", "price", "units", "limit", "state")
NO_MODULE = ("", None, "core")          # the trainings of the base rules
NL = "\n"
UNITS_MAX = 1000                       # the units spin box range (the limit is checked by the command)
QUAL_ROWS = 6                          # package 79: the rows of the item qualifications shown before scrolling
PRICE_AIR, ROOM_DOWN = 3, 10000        # package 79: characters / px of air of a wrapped price (UI)


class TrainingPage(Page):
    TAB = "training"
    COLS = ("name", "qualification", "bought")
    ACTIONS = ("qualify",)
    REMOVABLE = True

    def removable(self):
        """Package 40 P4: the selected catalog training the character has (units > 0)."""
        r = self.catalog.currentRow()
        if not 0 <= r < len(self.cat_rows):
            return None
        tid = self.cat_rows[r][0]
        return ("trainings", tid) if any(t.tid == tid for t in self.session.character.trainings) else None

    def press(self, key):
        if key == REMOVE and self.removable() is None:
            self.say("tabs_page.training.not_taken")             # package 77: a silent button
            return None
        return super().press(key)

    def __init__(self, block):
        super().__init__(block)
        root = self.layout()
        actions = root.takeAt(root.count() - 1).layout()       # the button bar of the qualification table
        actions.setParent(None)
        root.removeWidget(self.table)
        root.removeWidget(self.empty)
        self.columns = QBoxLayout(QBoxLayout.TopToBottom)       # package 79: side by side when the tab is wide
        root.addLayout(self.columns, 1)
        self.left, self.right = QWidget(), QWidget()
        for side in (self.left, self.right):
            box = QVBoxLayout(side)
            box.setContentsMargins(0, 0, 0, 0)
        self.columns.addWidget(self.left)
        self.columns.addWidget(self.right, 1)
        lay = self.left.layout()
        lay.addWidget(self.table)
        lay.addWidget(self.empty)
        lay.addLayout(actions)
        from wp.ui.purchase_bar import PurchaseBar
        self.purchases = PurchaseBar(self)                # package 41 P5: every training purchase with a command
        lay.addWidget(self.purchases)
        from wp.ui.purchase_dialog import StructuredBar
        self.structured = StructuredBar(self)             # package 42 P3: the purchases with a structured input
        lay.addWidget(self.structured)
        from wp.ui.mastery_panel import MasteryPanel
        self.mastery = MasteryPanel(self)                 # package 78: every weapon group, its level and bonuses
        lay.addWidget(self.mastery)
        lay.addStretch(1)
        lay = self.right.layout()
        self.cat_title = QLabel()
        self.cat_title.setObjectName("block_title")
        lay.addWidget(self.cat_title)
        self.show_locked = QCheckBox()
        self.show_locked.toggled.connect(lambda _=False: self._show())
        lay.addWidget(self.show_locked)
        self.search = QLineEdit()          # package 52: find a training (a qualification) by a part of its name
        self.search.textChanged.connect(lambda _=None: self._show())
        lay.addWidget(self.search)
        self.catalog = QTableWidget(0, len(CAT_COLS))
        self.catalog.verticalHeader().setVisible(False)
        self.catalog.setSelectionBehavior(QTableWidget.SelectRows)
        self.catalog.setSelectionMode(QTableWidget.SingleSelection)
        lay.addWidget(self.catalog, 1)
        bar = FlowLayout()                 # package 67: the buttons wrap, a Russian word is never cut
        self.units = QSpinBox()
        self.units.setRange(1, UNITS_MAX)
        self.buy_button = cp.by_key(QPushButton(), "buy")
        self.buy_button.clicked.connect(lambda _=False: self.buy())
        bar.addWidget(self.units)
        bar.addWidget(self.buy_button)
        self.slots_button = QPushButton()  # package 59 (GP31): the Sources of the base slots
        self.slots_button.setObjectName("small")
        self.slots_button.clicked.connect(lambda _=False: self.open_slot_sources())
        bar.addWidget(self.slots_button)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.cat_rows = []

    def fit_catalog(self):
        """Beside the purchases the price column takes what is left and wraps; else the columns as everywhere."""
        head, side = self.catalog.horizontalHeader(), self.catalog.verticalHeader()
        if self.wide():
            for c in range(len(CAT_COLS)):
                head.setSectionResizeMode(c, QHeaderView.Stretch if CAT_COLS[c] == "price" else
                                          QHeaderView.ResizeToContents)
            side.setSectionResizeMode(QHeaderView.Interactive)
            QTimer.singleShot(0, self.wrap_prices)
        else:
            for c in range(len(CAT_COLS)):
                head.setSectionResizeMode(c, QHeaderView.Interactive)
            side.setSectionResizeMode(QHeaderView.Interactive)
            fit_columns(self.catalog)
            fill_width(self.catalog)

    def wrap_prices(self):
        """The rows as high as the wrapped prices (Qt cuts a text that is a pixel too long for one line: a little is
        taken off the width, as in flow_layout)."""
        if not self.wide():
            return
        t, col = self.catalog, CAT_COLS.index("price")
        t.resizeRowsToContents()
        fm = t.fontMetrics()
        room = max(1, t.columnWidth(col) - PRICE_AIR * fm.averageCharWidth())
        for r in range(t.rowCount()):
            need = fm.boundingRect(QRect(0, 0, room, ROOM_DOWN), Qt.TextWordWrap, t.item(r, col).text()).height()
            need += PRICE_AIR
            if t.rowHeight(r) < need:
                t.verticalHeader().resizeSection(r, need)

    def wide(self):
        """Two columns: the tab has the whole window and is wide enough (package 79)."""
        return self.expanded() and self.width() >= SHELL["big_tabs"]["two_columns"] * self.block.scale

    def arrange_columns(self):
        way = QBoxLayout.LeftToRight if self.wide() else QBoxLayout.TopToBottom
        if self.columns.direction() != way:
            self.columns.setDirection(way)
            side = way == QBoxLayout.LeftToRight
            self.columns.setStretch(0, 2 if side else 0)
            self.columns.setStretch(1, 3 if side else 1)
            self.fit_catalog()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.arrange_columns()
        QTimer.singleShot(0, self.wrap_prices)

    def sync_expand(self):
        super().sync_expand()
        if hasattr(self, "columns"):
            self.arrange_columns()

    def open_slot_sources(self):
        from wp.ui.sources_dialog import open_sources
        return open_sources(self.block.win, "base_slots") if self.block.win is not None else None

    def show_data(self, tr, s):
        v = s.view("training")
        from wp.app import number_tips as nt      # package 59 (GP31): the base slots hover and Sources
        self.slots_button.setText(tr("tabs_page.base.slots_button"))
        self.slots_button.setToolTip(nt.tip(tr, s, "base_slots"))
        self.summary.setToolTip(nt.tip(tr, s, "base_slots"))
        tp, level, slots, reactions, comfort, attention = tl.training_summary(v)
        self.summary.setText(tr("tabs_page.training.summary", tp=tp, level=level, slots=slots, reactions=reactions,
                                comfort=comfort, attention=attention))
        rows = tl.qualification_rows(s.character.items, s.view("items")["items"])
        self.fill(rows, [(name, top, tr("qualification.level", level=level, top=top)) for _iid, name, top, level in rows])
        self.table.setVisible(bool(rows))                  # package 79: nothing to qualify = no table, line or button
        self.empty.setVisible(False)
        self.buttons["qualify"].setVisible(bool(rows))
        if rows:
            fit_height(self.table, QUAL_ROWS)
        self.purchases.show_data(tr)
        self.structured.show_data(tr)
        self.mastery.show_data(tr, s)
        self.cat_title.setText(tr("tabs_page.training.catalog"))
        self.show_locked.setText(tr("tabs_page.training.show_locked"))
        self.search.setPlaceholderText(tr("tabs_page.training.search"))
        self.buy_button.setText(tr("tabs_page.training.buy"))
        self.catalog.setHorizontalHeaderLabels([tr("tabs_page.col." + c) for c in CAT_COLS])
        links = s.view("links")
        danger = cp.danger_color(s, self.block.win)
        warn = cp.warning_color(s, self.block.win)
        show = self.show_locked.isChecked()
        cat = [(tid, name, module, price, units, limit, ok, why)
               for tid, name, module, price, units, limit, ok, why in s.view("trainings")
               if (ok or show or units)            # a taken one is always listed (package 50, GP12)
               and tl.name_found(name, self.search.text())]
        self.cat_rows = cat
        texts_of = ui_data.training_texts(s, tr)          # package 55: the text and the price formula on hover
        self.catalog.setRowCount(len(cat))
        for i, (tid, name, module, price, units, limit, ok, why) in enumerate(cat):
            state = tr("tabs_page.training.open") if ok else ui_data.lock_text(s, tr, why)    # names (GP69)
            texts = (name, ui_data.module_name(module) if module not in NO_MODULE else tr("tabs_page.module.core"), price, units,
                     "" if limit is None else limit, state)
            for c, t in enumerate(texts):
                it = QTableWidgetItem(str(t))
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                short = price - s.character.training if CAT_COLS[c] == "price" and isinstance(price, int) else 0
                missing = tr("catalog_col.missing", n=short) if short > 0 else ""    # package 79b
                if missing:
                    it.setForeground(QColor(warn))
                it.setToolTip(tl.link_tooltip(links, "training:" + tid, tr, danger,
                                              NL.join(x for x in (missing, state, texts_of.get(tid, "")) if x)))
                self.catalog.setItem(i, c, it)
        self.catalog.setColumnHidden(CAT_COLS.index("module"), len({r[2] or "core" for r in cat}) < 2)   # package 80
        self.fit_catalog()
        self.buy_button.setEnabled(bool(cat))
        if REMOVE in self.buttons:      # package 50: Remove acts on the catalog list, not on the qualification rows
            self.buttons[REMOVE].setEnabled(bool(cat))

    def select_training(self, tid):
        ids = [r[0] for r in self.cat_rows]
        self.catalog.selectRow(ids.index(tid))

    def buy(self, units=None):
        r = self.catalog.currentRow()
        if not 0 <= r < len(self.cat_rows):
            self.say("tabs_page.pick_row")
            return None
        entry = ui_data.catalog_entry(self.session, "trainings", self.cat_rows[r][0])
        if entry and entry.get("purchase"):     # package 55: the purchase window of the SAME command (DESIGN.md 7)
            from wp.app import purchase_forms as pf
            from wp.ui.purchase_dialog import open_purchase
            return None if self.block.win is None else open_purchase(self.block.win, pf.CATALOG + entry["id"])
        return self.run("buy_training", training=entry, units=int(units or self.units.value()))

    def act(self, key):
        row = self.selected()
        if row is None:
            return None
        iid, _name, _top, level = row
        return self.run("buy_item_qualification", iid=iid, to_level=level + 1)
