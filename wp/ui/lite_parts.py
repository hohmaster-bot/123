"""The small parts of Lite at the edges of the screen (package 96.1; drawings ergo_lite.html, ergo_lite_more.html): the resources, the
statuses, the buttons, the message; the actions, the AC with the saves, the class row, the creatures and the keys: lite_fight.py.

A Part says what it holds (fill), whether it is there (here) and how large it is for a room (want); lite_corner.py puts it at its place.
Every press goes to the block of the new main screen that does it (lite_engine.py); its card opens beside the part."""
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QPainter, QRegion
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from wp.app import class_row as cr
from wp.app import quick_cells as qc
from wp.app import key_table as kt
from wp.app import state_facts as sf
from wp.i18n import numbers as num
from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_statuses as nst
from wp.ui import skins
from wp.ui import tube_logic as tl
from wp.ui import vulnerable
from wp.ui.blocks import fresh
from wp.ui.layout_spec import SPEC
from wp.ui.lite_engine import near
from wp.ui.ns_res_rows import Press, SupplyRow
from wp.ui.resource_row import HP, POOL, RES
from wp.ui.tube import color

CORNERS = SPEC["lite_corners"]
DOTS = "\u22ef"
GOOD, BAD = "good", "bad"


def px(scale, name):
    v = CORNERS[name]
    return [max(1, round(x * scale)) for x in v] if isinstance(v, list) else max(1, round(v * scale))


def small(text, bold=False):
    w = nk.label(text, "lite")
    nk.paint(w, "strong", bold or None)
    return w


class Bar(QWidget):
    """The thin bar under a resource."""

    def __init__(self, token):
        super().__init__()
        self.token, self.part, self.colors = token, 0.0, {}

    def put(self, have, most, colors):
        self.part, self.colors = tl.fill(have, most), colors
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if skins.now() is not None:
            skins.now().bar(p, self.rect(), self.part, self.token)
            return p.end()
        r, round_ = QRect(self.rect()).adjusted(0, 0, -1, -1), max(1, self.height() // 2)
        p.setPen(color(self.colors.get("control_outline")))
        p.setBrush(color(self.colors.get("tube_empty")))
        p.drawRoundedRect(r, round_, round_)
        wide = int((r.width() - 2) * self.part)
        if wide > 0:
            p.setPen(Qt.NoPen)
            p.setBrush(color(self.colors.get(self.token)))
            p.drawRoundedRect(r.adjusted(1, 1, wide - r.width() + 1, 0), round_, round_)
        p.end()


class Part(Sheet):
    KIND = ""

    def __init__(self, lite):
        super().__init__(lite)
        self.lite, self.win, self.scale = lite, lite.win, 1.0
        self.setObjectName("block")

    @property
    def session(self):
        return self.lite.session

    @property
    def engine(self):
        return self.lite.engine

    def here(self):
        return True

    def fill(self, tr, session):
        """What it shows now."""

    def want(self, room):
        """(width, height) for at most so much width; what was just made is measured now, not an event later."""
        fresh(self)
        self.layout().activate()
        got = self.layout().totalSizeHint()
        return min(room, got.width()), got.height()

    def region(self):
        """What of it is really there: the rest belongs to the program underneath."""
        return QRegion(self.rect())

    # what a plate of Lite asks of its block
    def retranslate(self, _tr):
        pass

    def set_gap(self, _gap):
        pass

    def apply_look(self, _colors, scale, _session):
        self.scale = scale

    def refresh(self, session):
        if session.character is not None:
            self.fill(self.win.tr, session)

    def least_height(self, width):
        return self.want(width)[1]

    want_height = least_height

    def pads(self, lay, gap=""):
        s = self.scale
        lay.setContentsMargins(px(s, "pad_x"), px(s, "pad_y"), px(s, "pad_x"), px(s, "pad_y"))
        lay.setSpacing(px(s, gap or "gap"))


def arrows(on_step, scale):
    out = []
    for sign, n in ((nk.LEFT, -1), (nk.RIGHT, 1)):
        b = nk.arrow(sign, lambda k=n: on_step(k))
        b.setFixedSize(px(scale, "arrow"), px(scale, "arrow"))
        out.append(b)
    return out


# ------------------------------------------------------------------ the resources
class Resource(QWidget):
    """150 px: the name, the arrows, the number, under them the bar. A press = its card."""

    def __init__(self, part, rid, kind, bar=True):
        super().__init__()
        self.part, self.rid = part, rid
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        s = part.scale
        self.head = Press(lambda: part.open(rid, self))
        row = QHBoxLayout(self.head)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(max(1, round(3 * s)))
        self.name, self.value = nk.Elided("", "lite"), small("", True)
        self.name.setProperty("strong", True)
        self.minus, self.plus = arrows(lambda n: part.step(rid, n), s)
        for w, stretch in ((self.name, 1), (self.minus, 0), (self.plus, 0), (self.value, 0)):
            row.addWidget(w, stretch)
        self.head.setFixedHeight(px(s, "line"))
        lay.addWidget(self.head)
        self.bar = Bar(RES["tokens"].get(kind, POOL)) if bar else None
        if bar:
            self.bar.setFixedHeight(px(s, "bar"))
            lay.addWidget(self.bar)
        else:
            lay.addStretch(1)
        self.setFixedSize(px(s, "resource"), px(s, "line") + px(s, "bar") + 2)

    def put(self, name, have, most, colors, tip=""):
        self.name.put(name)
        self.value.setText(num.of(have, most) if most is not None else str(have))
        nk.paint(self.value, "tone", "danger" if have < 0 else "")
        if self.bar is not None:
            self.bar.put(have, most, colors)
        self.head.setToolTip(tip)


class Resources(Part):
    KIND = "resources"
    OVER = "overload:"

    def __init__(self, lite):
        super().__init__(lite)
        self.setObjectName("lite_bare")
        self.plates, self.box = [], QWidget(self)              # a plate for each row: an uneven one covers less of the game
        self.box.setObjectName("list_inner")
        self.items, self.made = {}, None

    def rows(self):
        """What a fight needs: the resources with a bar and the pools of the class; the counted things are in the card "Stocks"."""
        block = self.engine["resources"]
        return [r for r in block._rows_of(block.view) if not r[4] or r[0].startswith(POOL + ":")]

    def fill(self, tr, session):
        block = self.engine["resources"]
        if block.view is None:
            return
        rows, view = self.rows(), block.view
        over = cr.overload_place(session) == cr.LEFT or bool(block.kept)
        want = (self.scale,) + tuple(r[0] for r in rows) + (self.OVER,) * over
        if want != self.made:
            cp.drop_focus(self)
            for w in self.items.values():
                w.hide()
                w.setParent(None)
                w.deleteLater()
            self.made = want
            self.items = {r[0]: Resource(self, r[0], r[1]) for r in rows}
            if over:
                self.items[self.OVER] = Resource(self, self.OVER, "", bar=False)
            for w in self.items.values():
                w.setParent(self.box)
                w.show()
        for rid, _kind, name, data, _low in rows:
            temp = " +%d" % view["temp_hp"] if rid == HP and view.get("temp_hp") else ""
            self.items[rid].put(name + temp, int(data["current"]), int(data["max"]), self.lite.colors, tr("lite.corner.resource_tip", name=name))
        if over:
            self.items[self.OVER].put(tr("class.overload"), int(view["overload"]), None, self.lite.colors, tr("lite.corner.resource_tip", name=tr("class.overload")))

    def step(self, rid, n):
        block = self.engine["resources"]
        return block.low_step(rid, n) if rid == self.OVER else block.press(rid, "plus" if n > 0 else "minus")

    def open(self, rid, at):
        if rid == self.OVER:
            return self.engine.attacks().overload_card(at)
        return self.engine["resources"].open_card(rid, at)

    def want(self, room):
        s = self.scale
        gap, side, high = px(s, "resource_gap"), px(s, "resource"), px(s, "line") + px(s, "bar") + 2
        x, y = px(s, "pad_x"), px(s, "pad_y")
        n = max(1, len(self.items))
        columns = max(1, min(CORNERS["resource_most"], n, (room - 2 * x + gap) // (side + gap)))
        rows = -(-n // columns)
        for i, w in enumerate(self.items.values()):
            w.move(x + (i % columns) * (side + gap), y + (i // columns) * (high + 2 * y + 2))
        while len(self.plates) < rows:
            f = Sheet(self)
            f.setObjectName("block")
            f.lower()
            self.plates.append(f)
        for i, f in enumerate(self.plates):
            f.setVisible(i < rows)
            count = min(columns, n - i * columns)
            f.setGeometry(0, i * (high + 2 * y + 2), count * (side + gap) - gap + 2 * x, high + 2 * y)
        wide, tall = columns * (side + gap) - gap + 2 * x, rows * (high + 2 * y + 2) - 2
        self.box.setGeometry(0, 0, wide, tall)
        return wide, tall

    def region(self):
        out = QRegion()
        for f in self.plates:
            if not f.isHidden():
                out += QRegion(f.geometry())
        return out


# ------------------------------------------------------------------ rows of buttons that are as wide as their words
class Row(Part):
    """Things in rows, wrapped at the width it gets; only the things themselves catch the mouse."""

    def __init__(self, lite):
        super().__init__(lite)
        self.setObjectName("lite_bare")
        self.things = []

    def clear(self):
        cp.drop_focus(self)
        for w in self.things:
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.things = []

    def chip(self, text, do, ask=None, tip="", tone="", look=lk.OPEN, wide=0, sign="", lead=""):
        b = nk.Button(text, "chip", look=look)
        b.sign, b.lead = sign, lead
        nk.paint(b, "tone", tone)
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do(b))
        b.asked.connect(lambda: (ask or do)(b))
        return self.add(b, wide)

    def add(self, w, wide=0):
        w.setParent(self)
        w.ensurePolished()
        if isinstance(w, nk.Button):
            before, after = w.sides()
            need = w.fontMetrics().horizontalAdvance(w.text()) + before + after + round(16 * self.scale)
            w.setFixedSize(round(wide * self.scale) if wide else min(need, px(self.scale, "chips_w")), px(self.scale, "chip"))
        w.show()
        self.things.append(w)
        return w

    def here(self):
        return bool(self.things)

    def want(self, room):
        gap, x, y, high, most = px(self.scale, "gap"), 0, 0, 0, 0
        for w in self.things:
            size = w.size() if w.minimumWidth() == w.maximumWidth() else w.sizeHint()
            if x and x + size.width() > room:
                x, y, high = 0, y + high + gap, 0
            w.setGeometry(x, y, size.width(), size.height())
            x, high = x + size.width() + gap, max(high, size.height())
            most = max(most, x - gap)
        return max(1, most), max(1, y + high)

    def region(self):
        out = QRegion()
        for w in self.things:
            if not w.isHidden():
                out += QRegion(w.geometry())
        return out


class Statuses(Row):
    KIND = "statuses"

    def fill(self, tr, session):
        self.clear()
        block = self.engine["statuses"]
        n = vulnerable.count(session)
        if n:
            self.chip("%s \u00d7%d" % (tr("state.vulnerability"), n), lambda at: vulnerable.card(self.engine["resources"], at), tip=sf.text(session), tone=BAD)
        items = {it.key: it for it in block.items}
        for key, b in block.cells.items():
            if key == nst.OFF:
                self.chip(b.text(), lambda at: block.off_card(at))
                continue
            it = items[key]
            self.chip(b.text(), lambda at, i=it: near(self.win, at, lambda: block.card(i, at)), tip=b.toolTip(),
                      tone=it.tone if it.tone in (GOOD, BAD) else "", sign=b.sign if b.sign == lk.CROSS else "").crossed.connect(lambda k=key: block.toggle(k))
        self.chip(tr("layout.status.add"), lambda _at: block.open_add(), tip=tr("lite.corner.status_tip"))


class Buttons(Row):
    """"Everything else", "Now possible", "Through", back, the menu, the mark of Roll20."""
    KIND = "menu"

    def __init__(self, lite):
        super().__init__(lite)
        self.roll = None
        self.buttons = {}

    def clear(self):
        if self.roll is not None and self.roll in self.things:
            self.things.remove(self.roll)
        super().clear()

    def fill(self, tr, session):
        self.clear()
        mode, out = self.lite.mode, self.buttons
        out.clear()
        out["rest"] = self.chip(tr("lite.corner.rest"), lambda _at: self.lite.open_rest(), tip=self.lite.key_tip("lite.corner.rest_tip", kt.REST),
                                wide=CORNERS["menu_w"], lead=lk.BARS)
        nk.paint(out["rest"], "chosen", self.lite.rest_open or None)
        now = self.engine["reminders"].entries() if self.engine["reminders"].session is not None else []
        if now or self.engine["reminders"].striking():
            out["now"] = self.chip(tr("lite.corner.now", n=len(now)) if now else tr("start_strip.short"), self.now_card, sign=lk.DOWN)
        out["through"] = self.chip(tr("lite.corner.through"), lambda _at: mode.through(), tip=mode.tip("through"))
        nk.paint(out["through"], "chosen", mode.passing or None)
        b = out["undo"] = self.chip("", lambda _at: session.undo(), tip=self.undo_tip(tr, session), wide=26, lead=lk.BACK)
        b.setAccessibleName(tr("lite.undo"))
        b.setEnabled(session.can_undo())
        out["full"] = self.chip(tr("lite.corner.full"), lambda _at: mode.act("full"), tip=mode.tip("full"))             # package 101, B4
        out["more"] = self.chip(DOTS, self.menu_card, tip=tr("lite.menu"), wide=26)
        out["more"].setAccessibleName(tr("lite.menu"))
        if self.roll is None and getattr(self.win, "roll20", None) is not None:
            self.roll = self.win.roll20.new_mark()
        if self.roll is not None:
            self.win.roll20.show_marks()
            if not self.roll.isHidden():
                self.add(self.roll)

    def undo_tip(self, tr, s):
        from wp.app import journal_text
        name = journal_text.command_name(s.undo_command(), s.setting("language")) if s.can_undo() else ""
        return tr("lite.undo_tip", name=name) if name else tr("lite.undo_none")

    def now_card(self, at):
        """What can be pressed now: the abilities of the class, the reminders, the choices of the start of a fight."""
        block, tr = self.engine["reminders"], self.win.tr
        found = block.entries()

        def fill(card):
            card.head(tr("ns.now_title"))
            for i, (words, name, do) in enumerate(found):
                if do is None:
                    card.note(words, "line")
                else:
                    card.button("now:%d" % i, name or words, do, tip=words)
            if block.striking():
                self.strip = __import__("wp.ui.start_strip", fromlist=["x"]).StartStrip(block)
                self.strip.fill(tr, self.session)
                card.outer.addWidget(self.strip)
        return nc.show(self.win, fill, at)

    def menu_card(self, at):
        """What a fight seldom needs: the counted things, the actions "Other", the modes of the program."""
        tr, mode, combat = self.win.tr, self.lite.mode, self.engine["combat"]

        def fill(card):
            card.head(tr("lite.menu"))
            if self.engine["resources"].supply:
                card.button("stocks", tr("lite.corner.stocks"), lambda: self.stocks(at)).dress(lk.OPEN)
            card.button("quick", tr("layout.lite.quick"), lambda: self.quick(at)).dress(lk.OPEN)
            card.button("arms", tr("arms.button"), lambda: near(self.win, at, combat.arms_card)).dress(lk.OPEN)
            card.button("moves", tr("move.button"), lambda: near(self.win, at, combat.moves_card)).dress(lk.OPEN)
            card.button("rest", tr("tab.rest"), lambda: near(self.win, at, combat.rest_card)).dress(lk.OPEN)
            card.button("other", tr("layout.act.rare").replace(nk.DOWN, "").strip(), lambda: near(self.win, at, combat.other_card)).dress(lk.OPEN)
            card.rule()
            for key in ("full", "fold", "editor", "settings", "exit"):
                card.button("mode:" + key, mode.name(key), lambda k=key: mode.act(k), tip=mode.tip(key))
        return nc.show(self.win, fill, at)

    def quick(self, at):
        """The cells of the quick panel: the same cells, the same presses as with their keys."""
        tr, s = self.win.tr, self.session
        lang = s.setting("language")

        def fill(card):
            card.head(tr("layout.lite.quick"))
            made = []
            for i, cell in enumerate(qc.view(s)["layout"]):
                st = qc.state(s, tr, lang, cell) if cell else None
                if st is None:
                    continue
                b = card._button("cell:%d" % i, st.name, lambda n=i: self.lite.press_cell(n), tip=qc.hover(tr, cell, st))
                b.tail = str(st.count or "")
                made.append(b)
            if made:
                card.choices(made)
            else:
                card.note(tr("lite.corner.no_cells"), "line")
                card.button("full", self.lite.mode.name("full"), lambda: self.lite.mode.act("full"))
        return nc.show(self.win, fill, at)

    def stocks(self, at):
        """The supplies, the comfort, the counters and the rerolls, as in the left column of the full window."""
        block, tr = self.engine["resources"], self.win.tr

        def fill(card):
            card.head(tr("lite.corner.stocks"))
            for key, row in block.supply.items():
                w = SupplyRow(key, lambda k=key: near(self.win, at, lambda: block.low_card(k)),
                              lambda n, k=key: (block.low_step(k, n), card.reload()))
                w.show_data(row.name.full, row.stepper.value.text(), card.scale, (row.stepper.minus.isEnabled(), row.stepper.plus.isEnabled()))
                card._rows().addWidget(w)
                card.buttons[key] = w
        return nc.show(self.win, fill, at)


# ------------------------------------------------------------------ the message
class Message(Part):
    """What was said last: "copied: ...", "Bow: 18 + 5 = 23, Hit", a refusal. Nothing to say = it is not there."""
    KIND = "message"

    def __init__(self, lite):
        super().__init__(lite)
        self.lay = QVBoxLayout(self)
        self.label = QLabel()
        self.label.setObjectName("message")
        self.label.setWordWrap(True)
        self.lay.addWidget(self.label)

    def fill(self, _tr, _session):
        self.pads(self.lay)

    def here(self):
        return bool(self.label.text())

    def want(self, room):
        wide = min(room, px(self.scale, "say_w"))
        inner = wide - 2 * px(self.scale, "pad_x") - 2
        need = self.label.fontMetrics().horizontalAdvance(self.label.text()) + 4
        if need < inner and "\n" not in self.label.text():
            wide, inner = need + 2 * px(self.scale, "pad_x") + 2, need
        return wide, self.label.heightForWidth(inner) + 2 * px(self.scale, "pad_y") + 2
