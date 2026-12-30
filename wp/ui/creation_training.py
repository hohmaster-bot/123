"""Step 4 of the creation window (package 82 B4, 102 A8): everything that costs training in one step, because it is one purse. On top the bar of the
purse; below it the page "Training" of the program with its own parts (ui/creation_list.py); a long list (spells, skills, own entries) opens over it."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import creation_gifts as gifts
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import creation_gift as gb
from wp.ui import creation_list
from wp.ui import creation_widgets as cw
from wp.ui import template_block
from wp.ui.creation_add import AddView
from wp.ui.creation_bar import PurseBar


class TrainingPage(cw.Page):
    def __init__(self, window):
        super().__init__(window)
        self.adding = ""               # the full list that is open over the page ("" = the page)
        self.list = None               # the page "Training" of the program (ui/creation_list.py)

    def refresh(self):
        if self.list is not None:      # it stays: only its rows are made anew
            self.lay.removeWidget(self.list)
            self.list.hide()
        super().refresh()

    def build(self, lay):
        for _hid, text in cv.hints(self.tr, self.session) if self.win.now.isHidden() else ():      # else they stand in "Not done yet"
            lay.addWidget(cw.label(text, "muted"))
        free = template_block.choices(self.tr, self.session, self.choose_free,
                                      own=lambda: template_block.own_group(self.win, self.refresh))     # package 87C S3
        if free is not None:
            lay.addWidget(free)
        if self.adding:
            lay.addWidget(AddView(self.win, self.adding, self.close_add))
            lay.addStretch(1)
            return
        if self.list is None:
            self.list = creation_list.make(self)
        lay.addWidget(self.list, 1)
        self.list.show()
        self.list.refresh(self.session)

    def choose_free(self, tid, key, value, label=""):
        r = self.session.choose_template(tid, key, value, label)
        if not r.ok:
            self.win.message(i18n.text_for(r, self.win.lang()))
        return r

    def build_top(self, lay):
        lay.addWidget(self.purse())

    def purse(self):
        tr, ch = self.tr, self.session.character
        box, lay = cw.frame()
        total = self.win.draft["training"] + gifts.points(self.session, gifts.TRAINING)
        left = ch.training
        line = tr("creation.purse_left", left=left, total=total)
        big = cw.label(line, "big")
        if left < 0:
            line = tr("creation.purse_over", n=-left)
            big = cw.label(line, "big")
            cp.state(big, cp.ERROR)
        big.setWordWrap(False)
        lay.addWidget(cw.flow(big, gb.points_button(tr, self.win, self.session, gifts.TRAINING, self.send)))
        shares = [(tile, tr("creation.tile." + tile), amount) for tile, amount in rows.spent(tr, self.session).items()]
        bar = PurseBar(self.win, shares, total, tr("creation.not_spent", n=max(0, left)),
                       tr("creation.purse_over", n=-left) if left < 0 else "")
        bar.picked.connect(lambda tile: QTimer.singleShot(0, self, lambda: self.show_tile(tile)))
        lay.addWidget(bar)
        return box

    def show_tile(self, tile):
        """A press on a share of the bar: what was bought."""
        self.adding = ""
        self.refresh()
        self.list.choose_part(creation_list.BOUGHT)

    def open_add(self, tile):
        self.adding = tile
        self.refresh()
        self.scroll.verticalScrollBar().setValue(0)

    def close_add(self):
        self.adding = ""
        self.refresh()


def receipt_block(win, receipt, total):
    """The receipt of all sections: grouped, each line with its price and a cross; refused lines say why."""
    tr = win.tr
    box, lay = cw.frame(tr("creation.receipt"))
    if not receipt:
        lay.addWidget(cw.label(tr("creation.receipt_empty"), "muted"))
    for tile, lines, spent in receipt:
        lay.addWidget(cw.label("%s - %d" % (tr("creation.tile." + tile), spent), "muted"))
        for key, name, price, refusal in lines:
            what = name if refusal else "%s - %d" % (name, price)
            line = QWidget()
            row = QHBoxLayout(line)
            row.setContentsMargins(0, 0, 0, 0)
            row.addWidget(cw.label(what), 1)
            row.addWidget(cw.button("\u2715", lambda k=key: win.session.remove(k), focus="receipt%d" % key,
                                    tip=tr("creation.remove")))
            lay.addWidget(line)
            if refusal is not None:
                lay.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], tr(
                    "creation.failed", why=i18n.text_for(refusal, win.lang()))), "warning"))
    lay.addWidget(cw.label(tr("creation.receipt_total", n=total), "block_title"))
    return box
