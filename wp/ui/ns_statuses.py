"""The statuses of the new main screen (package 94 B.6): one row on the four columns: "On the hero", a cell for each status, the
last one "+ Status". Only what acts on the hero stands here (what changes an attack stands in the attacks: wp/app/main_rows.py; a creature
stands in the strip above). A
press of either button = the card of the status: what it does, the stacks 1 ... 9, the rounds with arrows, Change, Take off, and under
"More" everything the former right click menu had."""
from wp.app import main_facts as mf
from wp.app import main_rows as mr
from wp.app import state_facts as sf
from wp.app import status_list as sl
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui.status_list import StatusBox, StatusesBlock

OFF = "off"
MOST_ROWS = 1                          # rows that are always there; more as the room allows (the weapons come first)


def short(tr, it):
    """"Vulnerability x2", "Poison 1d4 . 2": the name, the stacks, the rounds left."""
    st = it.data if it.what == sl.STATUS else None
    out = it.name or sl.title(tr, it)
    if st is not None:
        out += sl.stack_mark(st)
    left = mf.rounds_left(st) if st is not None else None
    return out + (nk.DOT + str(left) if left else "")


class NewStatuses(StatusesBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.message.setParent(None)
        self.old = nk.store(self)
        self.cells = {}
        self.grid = nk.Grid()
        self.words = nk.label("", "title")
        self.plus = nk.Button("", "b", look=lk.OPEN)
        self.plus.clicked.connect(lambda _=False: self.open_add())
        self.box.addWidget(self.scrolling(self.grid, nk.PX["button"]))
        self.box.addWidget(self.message)

    def set_scale(self, scale, _tight=False):
        nk.margins(self.box, scale)
        self.box.setSpacing(nk.px(scale, "between_y"))
        self.grid.set_scale(scale)
        self.stale = True

    def set_gap(self, _gap):
        self.set_scale(self.scale)

    def least_content(self, room):
        row = nk.px(self.scale, "button") + nk.px(self.scale, "between_y")
        return min(self.content_height(room), MOST_ROWS * row - nk.px(self.scale, "between_y"))

    def set_fold(self, fold, one_row):
        pass

    def content_width(self):
        return 1

    def content_height(self, room):
        return self.grid.lay.totalMinimumSize().height()

    def _fit(self):
        pass

    def _box(self, _it, _visible):
        """The rows of the former screen are not built: a cell stands for a status here."""

    def _show(self):
        super()._show()
        if self._tr is None or self.session is None or self.session.character is None:
            return
        tr = self._tr
        self.words.setParent(None)
        self.plus.setParent(None)
        for w in (self.words, self.plus):
            if w in self.grid.things:
                self.grid.things.remove(w)
        self.grid.clear()
        self.cells = {}
        self.words.setText(tr("status.on_hero"))
        self.plus.setText(tr("layout.status.add"))
        self.grid.put(self.words)
        in_attacks = mr.status_keys(self.session)
        vulnerable = sf.status(self.session.character)          # it stands in the header (R5)
        in_header = (vulnerable.sid,) if vulnerable is not None else ()
        on, off = sl.split(self.items, sl.ALL)
        for it in on:
            if it.key in in_attacks or it.key in in_header:
                continue
            b = self.cells[it.key] = nk.Button(short(tr, it), "b", look=lk.OPEN)
            b.setProperty("src", it.kind)
            b.mood = it.tone
            self.dress_cell(b, it, self.tip(it))
            b.clicked.connect(lambda _=False, i=it: self.card(i))
            b.asked.connect(lambda i=it: self.card(i))
            self.grid.put(b)
        if off:                                    # the ones that wait switched off: one cell with their card
            b = self.cells[OFF] = nk.Button(tr("statuses.off_line", n=len(off)), "b", look=lk.OPEN)
            b.short = tr("statuses.off_short", n=len(off))
            b.clicked.connect(lambda _=False: self.off_card(b))
            self.grid.put(b)
        self.grid.put(self.plus)
        self.set_scale(self.scale)

    def dress_cell(self, b, it, tip):
        """The cross takes it off with one press; what somebody holds has none and says who (package 101, B2; Lite asks here too)."""
        who = sl.holder(self.session, it)
        if sl.may_take_off(self.session, it):
            b.sign = lk.CROSS
            b.crossed.connect(lambda k=it.key: self.toggle(k))
            tip += "\n" + self._tr("status.cross_tip")
        elif who:
            tip += "\n" + self._tr("status.held", name=who)
        b.setToolTip(tip)
        return b

    # ------------------------------------------------------------ the cards
    def _now(self, key):
        return next((x for x in sl.items(self.session) if x.key == key), None)

    def off_card(self, at):
        """The ones that are switched off, by their kinds; a press switches one on."""
        tr = self._tr

        def fill(card):
            card.head(tr("statuses.off_title"))
            off = sl.split(sl.items(self.session), sl.ALL)[1]
            kinds = [it.kind for it in off]
            made = []
            for it in sorted(off, key=lambda x: kinds.index(x.kind)):
                b = card._button(it.key, sl.title(tr, it), lambda k=it.key: self.toggle(k), tip=tr("status_kind." + it.kind) + "\n" + self.tip(it))
                made.append(nk.paint(b, "left", True))
            card.choices(made)
        return nc.show(self.win, fill, at)

    def card(self, it, at=None):
        if it.what != sl.STATUS:
            return self.open_item(it)
        return nc.show(self.win, lambda c: self.fill(c, it.key), at or self.cells.get(it.key, self))

    def fill(self, card, key):
        tr, it = self._tr, self._now(key)
        if it is None:                             # it ended
            card.close()
            return
        st = it.data
        card.head(sl.title(tr, it), sl.info(tr, it))
        for text in sl.tip(tr, self.session, it).split(sl.NL)[1:]:
            if text.strip():
                card.note(text, "line")
        box = StatusBox(self, it)                  # its menu knows everything that can be done with this status
        menu = box.menu()
        box.setParent(card)
        box.hide()
        card.box = box
        if not st.attacks:
            card.note(tr("card.stacks"))
            card.outer.addWidget(self.digits(card, it.key, st))
        left = mf.rounds_left(st)
        if left is not None and it.active:
            s = nk.Stepper(lambda n: card.answer(self.run("set_status_duration", sid=key, remaining=max(0, left + n))), "line")
            s.put(left)
            s.set_scale(card.scale, least=30)
            card.named(tr("card.rounds"), s)
        for text, tick in box.conditions.items():
            card.button("condition:" + text, text, lambda t=text, on=not tick.isChecked(): self.condition(t, on), keep=True, checked=tick.isChecked())
        card.rule()
        card.line(("change", tr("card.change_it"), lambda: self.edit(key)),
                  ("off", tr("statuses.end") if it.active else tr("statuses.on"), lambda: self.toggle(key), {"kind": "primary"}))
        skip = ("switch",)
        more = [(k, a) for k, a in menu.acts.items() if k not in skip and not k.startswith("condition:")]
        for k, a in more:
            card.button("more:" + k, a.text(), a.trigger, checked=a.isChecked() if a.isCheckable() else None)
        for k in [k for k in card.buttons if k.startswith("more:")]:
            card.buttons[k].hide()
        card.button("more", tr("card.more"), lambda: self.unfold(card), keep=True).dress(lk.OPEN)
        card.buttons["more"].clicked.disconnect()
        card.buttons["more"].clicked.connect(lambda _=False: self.unfold(card))

    def unfold(self, card):
        for k, b in card.buttons.items():
            if k.startswith("more:"):
                b.show()
        card.buttons["more"].hide()
        card.fit()
        if card.anchor is not None and card.isVisible():
            card.place(card.anchor)

    def digits(self, card, key, st):
        """1 ... 9: one press sets the stacks."""
        numbers = sl.stack_numbers(st)
        g, now = nk.Grid(len(numbers)), max(numbers[0], st.stacks)
        g.lay.setHorizontalSpacing(2)
        for n in numbers:
            b = nk.Button(str(n), "small")
            b.setCheckable(True)
            b.setChecked(n == now)
            b.clicked.connect(lambda _=False, v=n: card.answer(self.run("set_status_stacks", sid=key, stacks=v)))
            card.buttons["stack:%d" % n] = b
            g.put(b)
        return g
