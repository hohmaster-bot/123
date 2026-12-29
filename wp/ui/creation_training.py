"""Step 4 of the creation window (package 82 B4): everything that costs training in one step, because it is one purse.
On top the bar of the purse; in the middle eight tiles, each one THE LIST of what the character has, changed right
there; on the right (a wide window) the receipt of all sections; quiet hints under the bar."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QMenu, QVBoxLayout, QWidget

from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import creation_gifts as gifts
from wp.i18n import i18n
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import creation_gift as gb
from wp.ui import ns_kit as nk
from wp.ui import ns_width as nw
from wp.ui import template_block
from wp.ui.creation_add import AddView
from wp.ui.creation_bar import PurseBar

TILE_WIDTH = 320                       # px: a tile is at least so wide at scale 100 % (the package text)
TILES_MOST = 3                         # tiles in a row at most
RECEIPT_FROM = 1300                    # px of the window at scale 1 from which the receipt stands on the right
PRICE_WIDTH, GAP, NAME_MOST = 58, 5, 130               # px at scale 1: the button of a price, between the parts of a row
NAME_SHARE, STATE_SHARE = 3, 2         # how the name and the state share what the buttons leave
RECEIPT_WIDTH = 270                    # px of the receipt column at scale 1


class TrainingPage(cw.Page):
    def __init__(self, window):
        super().__init__(window)
        self.adding = ""               # the tile whose full list is open ("" = the tiles)
        self.receipt_open = False
        self.shape = None              # (columns, receipt on the right) of the last build
        self.boxes = {}

    def scale(self):
        return asc.number(self.win.main.session)

    def layout_now(self):
        wide = self.win.width() >= RECEIPT_FROM * self.scale()
        room = self.width() - (int(RECEIPT_WIDTH * self.scale()) if wide else 0)
        columns = max(1, min(TILES_MOST, room // int(TILE_WIDTH * self.scale())))
        return columns, wide

    def resized(self):
        if self.shape is not None and self.layout_now() != self.shape:
            QTimer.singleShot(0, self, self.refresh)

    def build(self, lay):
        columns, wide = self.shape = self.layout_now()
        for _hid, text in cv.hints(self.tr, self.session) if self.win.now.isHidden() else ():      # else they stand in "Not done yet"
            lay.addWidget(cw.label(text, "muted"))
        free = template_block.choices(self.tr, self.session, self.choose_free,
                                      own=lambda: template_block.own_group(self.win, self.refresh))     # package 87C S3
        if free is not None:
            lay.addWidget(free)
        receipt = rows.receipt(self.tr, self.session)
        total = sum(t for _tile, _lines, t in receipt)
        if not wide:
            lay.addWidget(cw.flow(cw.button(
                "%s %s" % (self.tr("creation.bought_total", n=total), "\u25be" if self.receipt_open else "\u25b8"),
                self.toggle_receipt, focus="receipt")))
            if self.receipt_open:
                lay.addWidget(receipt_block(self.win, receipt, total))
        row = QHBoxLayout()
        middle = QWidget()
        inner = QVBoxLayout(middle)
        inner.setContentsMargins(0, 0, 0, 0)
        if self.adding:
            inner.addWidget(AddView(self.win, self.adding, self.close_add))
        else:
            inner.addLayout(self.tiles(columns))
        inner.addWidget(gb.listing(self))
        inner.addStretch(1)
        row.addWidget(middle, 1)
        if wide:
            side = receipt_block(self.win, receipt, total)
            side.setFixedWidth(int(RECEIPT_WIDTH * self.scale()))
            column = QVBoxLayout()
            column.addWidget(side)
            column.addStretch(1)
            row.addLayout(column)
        lay.addLayout(row)
        lay.addStretch(1)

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

    def toggle_receipt(self):
        self.receipt_open = not self.receipt_open
        self.refresh()

    def show_tile(self, tile):
        if self.adding:
            self.adding = ""
            self.refresh()
        box = self.boxes.get(tile)
        if box is not None:
            QTimer.singleShot(0, self, lambda: self.scroll.ensureWidgetVisible(box))

    def open_add(self, tile):
        self.adding = tile
        self.refresh()
        self.scroll.verticalScrollBar().setValue(0)

    def close_add(self):
        self.adding = ""
        self.refresh()

    # ------------------------------------------------------------ the tiles
    def tiles(self, columns):
        grid = QGridLayout()
        stacks, heights = [], [0] * columns
        for c in range(columns):
            stack = QVBoxLayout()
            grid.addLayout(stack, 0, c)
            grid.setColumnStretch(c, 1)
            stacks.append(stack)
        spent = rows.spent(self.tr, self.session)
        self.boxes = {}
        for tile in rows.order(self.session):
            found = rows.rows(self.tr, self.session, tile)
            column = heights.index(min(heights))
            box = self.boxes[tile] = self.tile(tile, found, spent.get(tile, 0))
            stacks[column].addWidget(box)
            heights[column] += 3 + sum(2 if r.detail else 1 for r in found)
        for stack in stacks:
            stack.addStretch(1)
        return grid

    def tile(self, tile, found, spent):
        tr = self.tr
        title = tr("creation.tile." + tile)
        box, lay = cw.frame(title + ("   " + tr("creation.spent", n=spent) if spent else ""))
        group = ""
        for i, row in enumerate(found):
            if row.group and row.group != group:
                group = row.group
                lay.addWidget(cw.label(group, "muted"))
            lay.addWidget(self.row(tile, i, row))
        if not found:
            lay.addWidget(cw.label(tr("creation.tile_empty"), "muted"))
        lay.addWidget(cw.flow(cw.button(tr("creation.add." + tile), lambda t=tile: self.open_add(t), focus="add_" + tile)))
        return box

    def row(self, tile, i, row):
        tr, key = self.tr, "%s%d" % (tile, i)
        out = QWidget()
        lay = QVBoxLayout(out)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        line = QWidget()
        cells = QHBoxLayout(line)
        cells.setContentsMargins(0, 0, 0, 0)
        cells.setSpacing(GAP)
        name = nk.Elided(row.name, "line")
        cells.addWidget(name, NAME_SHARE)
        if row.value:
            cells.addWidget(cw.label(row.value, "value", False))
        said = nk.DOT.join(x for x in ("" if row.menu else row.mark, row.state) if x)
        if said:
            name.setFixedWidth(min(nw.words(row.name), int(NAME_MOST * self.scale())))        # package 97, C1: the state gets all the rest
            cells.addWidget(nk.Elided(said, "word"), STATE_SHARE)
        parts = []
        sign = gb.mark(tr, self.win, self.session, rows.gifts_of(self.session, row))
        if sign is not None:
            parts.append(sign)
        if row.minus is not None:
            b = cw.button("\u2212", lambda: self.session.remove(row.minus), focus=key + "-", tip=tr("creation.minus"))
            parts.append(b)
        if row.plus is not None and not row.buy:
            parts.append(self.price_button("+" if row.price is None else str(row.price), row, key, tr("creation.plus")))
        elif row.plus is not None:
            free = row.price is None
            parts.append(self.price_button(tr("creation.buy") if free else str(row.price), row, key,
                                           "" if free else tr("creation.buy_for", n=row.price)))
        if row.given() is not None:
            command, params = row.given()
            parts.append(gb.of_purchase(tr, self.win, self.session, command, params, self.send, key + "g"))
        if row.menu:
            parts.append(self.menu(row, key))
        if row.pick is not None:
            parts.append(cw.button(tr("creation.choose_bonus"), lambda: self.bonus(row.pick[0]), focus=key + "p",
                                   kind=cp.PRIMARY))
        if row.cross is not None:
            parts.append(cw.button("\u2715", lambda: self.session.remove(row.cross), focus=key + "x",
                                   tip=tr("creation.remove")))
        for w in parts:
            cells.addWidget(w)
        lay.addWidget(line)
        if row.detail:
            lay.addWidget(cw.label(row.detail, "muted"))
        return out

    def price_button(self, text, row, key, tip):
        """The price is the button (package 95.6): one column of them; too little = grey, with what is missing."""
        can = self.affordable(row.price)
        if not can:
            tip = self.tr("ns.train.short", have=self.session.character.training, need=row.price)
        b = cw.button(text, lambda: self.run(row.plus), focus=key + "+", tip=tip, enabled=can)
        b.setFixedWidth(int(PRICE_WIDTH * self.scale()))
        return b

    def affordable(self, price):
        return price is None or price <= self.session.character.training

    def menu(self, row, key):
        """The mark of the row is the button of its small menu (a tier: one up or back)."""
        b = cw.button(row.mark or "\u2026", focus=key + "m", tip=self.tr("creation.more"))
        menu = QMenu(b)
        for text, command, params in row.menu:
            action = menu.addAction(text)
            if command == "remove":
                action.triggered.connect(lambda _=False, k=params: QTimer.singleShot(0, self, lambda: self.session.remove(k)))
            else:
                action.triggered.connect(lambda _=False, c=(command, params): QTimer.singleShot(0, self, lambda: self.run(c)))
        b.setMenu(menu)
        return b

    def run(self, what):
        command, params = what
        return self.send(command, **params)

    def bonus(self, wid):
        from wp.ui.mastery_panel import BonusDialog
        dlg = self.win.form_dialog = BonusDialog(self.win, wid)
        if not self.win.quiet:
            dlg.open()
        return dlg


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
