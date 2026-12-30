"""The list of the step "Training" (package 102, A8): the page "Training" of the program (ui/ns_training.py) inside the creation: its parts as buttons,
its rows, its card at the right. Every press is a choice of the draft; the card also gives it as a gift of the GM or takes the last step back."""
from PySide6.QtCore import QTimer

from wp.app import creation_lines as cl
from wp.app import creation_offers as co
from wp.app import creation_rows as rows
from wp.app import training_lines as tln
from wp.app import weapon_pick
from wp.ui import auto_scale as asc
from wp.ui import creation_abilities
from wp.ui import creation_gift as gb
from wp.ui import ns_kit as nk
from wp.ui import ns_width as nw
from wp.ui.ns_training import NewTraining

BOUGHT = "bought"
CARD_FROM = 900                        # px at scale 1: a narrower step has no card at the right, a press on a row opens the small one


class Host:
    """What a page of the tabs asks its block for, over the creation window."""

    def __init__(self, page):
        self.page, self.win, self.pid, self.item = page, page.win, "creation", {"id": "creation"}

    session = property(lambda self: self.win.session)
    scale = property(lambda self: asc.number(self.win.main.session))

    def run(self, command, **params):
        return self.page.send(command, **params)

    def step(self, result):
        return result


class CreationList(NewTraining):
    """The page of the program with the lines of a new hero."""

    MASTERY_PART = False

    def __init__(self, page):
        self.step, self.folded = page, set()
        super().__init__(Host(page))
        for w in (self.title, self.points, self.feats_button, self.wide_button, self.locked_button):
            w.setParent(self.away)
        self.wide_now = None

    def whole(self):
        return self.width() >= CARD_FROM * self.block.scale

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.wide_now is not None and self.whole() != self.wide_now:
            QTimer.singleShot(0, self, self._show)

    def is_open(self, group):
        return group not in self.folded

    def turn(self, group):
        (self.folded.discard if group in self.folded else self.folded.add)(group)
        self._show()

    def found_lines(self, tr, s):
        self.wide_now = self.whole()
        return cl.lines(s, tr, self.picks, self.words)

    def show_data(self, tr, s):
        part = self.part
        super().show_data(tr, s)
        if part != self.part:                         # a narrow step keeps the chosen part too
            self.part = part
            super_part = self.whole
            self.whole = lambda: True
            try:
                super().show_data(tr, s)
            finally:
                self.whole = super_part
                self.side.setVisible(self.whole())

    def _chips(self, tr, groups, whole):
        receipt = rows.receipt(tr, self.session)
        self.count = sum(len(lines) for _t, lines, _n in receipt)
        super()._chips(tr, [BOUGHT] + groups, whole)
        b = self.chip_buttons[BOUGHT]
        b.setText(tr("creation.bought_chip", n=self.count))
        b.setProperty("focus_key", "receipt")
        if "stats" in self.chip_buttons:
            self.chip_buttons["stats"].setText(tr("creation.stats_group"))
        for b in self.chip_buttons.values():
            b.ensurePolished()
            b.setFixedWidth(nw.natural(b, 0))
        self.chips.setVisible(True)

    def _rows(self, tr, s, found, scale):
        if self.part != BOUGHT:
            return super()._rows(tr, s, found, scale)
        from wp.ui.creation_training import receipt_block
        nk.clear(self.lines)
        self.kept, self.shown_lines = {}, {}
        receipt = rows.receipt(tr, s)
        self.lines.addWidget(receipt_block(self.block.win, receipt, sum(t for _i, _l, t in receipt)))
        self.lines.addWidget(gb.listing(self.step))
        self.lines.addStretch(1)

    def _row(self, tr, line, scale):
        w = super()._row(tr, line, scale)
        kept = self.kept[line.key]
        kept["buy"].setProperty("focus_key", "buy_" + line.key)
        kept["buy"].setAutoDefault(False)
        return w

    @staticmethod
    def price_words(tr, line):
        if line.command == cl.OPEN + cl.TREE:
            return tr("ns.train.open")
        return tr("creation.pick_window") if line.window else NewTraining.price_words(tr, line)

    @staticmethod
    def main_words(tr, line):
        return CreationList.price_words(tr, line) if line.window else NewTraining.main_words(tr, line)

    def group_title(self, tr, group):
        return tr("creation.stats_group") if group == "stats" else super().group_title(tr, group)

    # ------------------------------------------------------------ the presses
    def buy_line(self, key):
        line = self.shown_lines[key]
        r = super().buy_line(key)
        if r is not None and getattr(r, "ok", False) and line.kind == tln.TEXT:
            self.picks.pop(key, None)
        return r

    def open_window(self, command):
        win, what = self.block.win, command[len(cl.OPEN):] if command.startswith(cl.OPEN) else ""
        if what == cl.TREE:
            return self.open_feats()
        if what == cl.OWN_ABILITY:
            return creation_abilities.open_form(win)
        return self.step.open_add(what) if what else super().open_window(command)

    def fill_card(self, card, key):
        super().fill_card(card, key)
        tr, line, s = self._tr, self.shown_lines.get(key), self.session
        if line is None or line.command.startswith(cl.OPEN) or line.window:
            return
        if line.command == weapon_pick.GRADE:
            price, no = co.check(s, weapon_pick.BASICS, line.params)
            if no is None or price is not None:
                card.button("basics", tr("training.basics_for", n=price if price is not None else ""), lambda: self.run(weapon_pick.BASICS, **line.params),
                            enabled=no is None, tip="" if no is None else self.words(no))
        back = cl.last_step(s, line)
        if back is None and line.command == weapon_pick.GRADE:
            back = rows._last_key(s, weapon_pick.BASICS, wid=line.params.get("wid"))
        no = co.gift_refusal(s, line.command, line.params) if line.params is not None and line.command != "add_race_language" else True
        if line.command != "add_race_language" and (line.value or not line.kind):
            card.button("gift", tr("creation.gift_it"), lambda: self.run("gift", do=line.command, params=line.params), enabled=no is None,
                        tip="" if no is None or no is True else self.words(no))
        if back is not None:
            card.button("back", tr("creation.step_back"), lambda: s.remove(back))


def make(page):
    """The list of the step; it stays the same widget, so the field of the search keeps its cursor."""
    out = CreationList(page)
    out.setParent(page.body)           # the style of the window counts before anything is measured
    out.ensurePolished()
    out.retranslate(page.win.tr)
    return out

