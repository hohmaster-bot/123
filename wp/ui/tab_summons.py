"""The tab "Summons" (package 89A A1): every creature of the character: the picture, the name, the HP bar, the rounds left, on or
off, "Open"; "Call..." (a template, the card of an ability), "New creature"; under them the reference cards (A5)."""
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import creature_view as cv
from wp.ui.skins.sheet import Sheet
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creature_card as cc
from wp.ui import creature_play as play
from wp.ui import creature_ref
from wp.ui.tab_pages import Page

ROW_PICTURE = 40                       # px at 100 %
BAR_W = 120


class SummonsPage(Page):
    TAB = "summons"
    NEEDS_ROW = False

    def __init__(self, block):
        super().__init__(block)
        root = self.layout()
        for w in (self.table, self.empty):
            root.removeWidget(w)
            w.setParent(self)
            w.hide()
        self.call, self.new = QPushButton(), QPushButton()
        for b, do in ((self.call, self.call_one), (self.new, self.new_one)):
            b.clicked.connect(lambda _=False, f=do: f())
            self.extra.addWidget(b)
        cp.kind(self.call, cp.PRIMARY)
        self.list = QWidget()
        self.rows_ = QVBoxLayout(self.list)
        self.rows_.setContentsMargins(0, 0, 0, 0)
        root.insertWidget(root.indexOf(self.bar), self.list) if root.indexOf(self.bar) >= 0 else root.addWidget(self.list)
        root.addStretch(1)
        self.row_buttons, self.refs = {}, []

    @property
    def win(self):
        return self.block.win

    def call_one(self):
        return play.call(self.win, self.block.run)

    def new_one(self):
        from wp.ui.creature_form import open_creature_form
        return open_creature_form(self.win, self.block.run)

    def show_data(self, tr, s):
        self.call.setText(tr("creature.call"))
        self.new.setText(tr("creature.new"))
        cp.drop_focus(self.list)
        while self.rows_.count():
            w = self.rows_.takeAt(0).widget()
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.row_buttons = {}
        found = cv.listed(s)
        for b in found:
            self.rows_.addWidget(self._row(tr, s, b))
        self.refs = creature_ref.refs(self, s)
        for w in self.refs:
            self.rows_.addWidget(w)
        self.summary.setText("" if found or self.refs else tr("creature.none"))
        self.summary.setVisible(not (found or self.refs))

    def _row(self, tr, s, b):
        h = b["head"]
        frame = Sheet()
        frame.setObjectName("block")
        lay = QVBoxLayout(frame)
        box, row = cc.flow()
        row.addWidget(cc.picture_label(s, b, int(ROW_PICTURE * asc.number(s))))
        name = QLabel(h["name"])
        name.setObjectName("row_label")
        row.addWidget(name)
        bar = cc.bar(self.win, h, BAR_W)
        bar.clicked.connect(lambda _r="", c=h["id"]: play.set_hp(self.win, self.block.run, c))
        bar.setToolTip(tr("creature.bar_tip"))
        row.addWidget(bar)
        kept = self.row_buttons[h["id"]] = {}
        for key, text, do in (
                ("open", tr("creature.open"), lambda c=h["id"]: self.win.creatures.apart(c)),
                ("switch", tr("creature.switch_off" if h["active"] else "creature.switch_on"),
                 lambda c=h["id"]: self.block.run("creature_toggle_active", cid=c))):
            btn = kept[key] = cp.by_key(QPushButton(text), key)
            btn.clicked.connect(lambda _=False, f=do: f())
            row.addWidget(btn)
        lay.addWidget(box)
        words = QLabel(cv.line(tr, b))
        words.setObjectName("danger" if h["down"] else "muted")
        words.setWordWrap(True)
        lay.addWidget(words)
        return frame

    def act(self, key):
        return None
