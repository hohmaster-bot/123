"""The parts of Lite a fight is played with (package 96.1; the common things: lite_parts.py): the actions with the round, morale and pain;
the AC with the three saves; the stance and the class row; the creatures; the keys of the wheels."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QRegion
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from wp.app import class_row as cr
from wp.app import creature_view as cv
from wp.app import key_table as kt
from wp.app import main_rows as mr
from wp.app import radial_data as rm
from wp.app import roll_read as rr
from wp.app.spell_reach import short_names
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import hover_card as hc
from wp.ui import ns_card as nc
from wp.ui import ns_class_row as ncr
from wp.ui import ns_head as nh
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_number
from wp.ui.blocks import fresh
from wp.ui.lite_engine import near
from wp.ui.lite_parts import CORNERS, Bar, Part, Row, arrows, px, small
from wp.ui.ns_res_rows import Press
from wp.ui.screen_blocks import SB

SAVES = ("fort", "ref", "will")
YOU = SB["ac_you"]


# ------------------------------------------------------------------ the actions
class Mini(QWidget):
    """"Morale < -4 >"."""

    def __init__(self, part, on_step, on_card):
        super().__init__()
        s = part.scale
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(max(1, round(3 * s)))
        self.head = Press(lambda: on_card(self))
        inner = QHBoxLayout(self.head)
        inner.setContentsMargins(0, 0, 0, 0)
        self.word, self.value = small(""), small("", True)
        inner.addWidget(self.word)
        self.value.setAlignment(Qt.AlignCenter)
        self.value.setMinimumWidth(round(20 * s))
        self.minus, self.plus = arrows(on_step, s)
        for w in (self.head, self.minus, self.value, self.plus):
            lay.addWidget(w)

    def put(self, word, value, may=True, tip=""):
        self.word.setText(word)
        self.value.setText(str(value))
        for b in (self.minus, self.plus):
            cp.grey(b, may, "no_fight")
        self.setToolTip(tip)


class Actions(Part):
    KIND = "actions"

    def __init__(self, lite):
        super().__init__(lite)
        self.lay = QHBoxLayout(self)
        self.squares, self.reactions, self.buttons, self.steps = [], [], {}, {}

    def fill(self, tr, session):
        cp.drop_focus(self)
        nk.clear(self.lay)
        self.pads(self.lay, "tight")
        self.squares, self.reactions, self.buttons, self.steps = [], [], {}, {}
        block, ident, s = self.engine["combat"], self.engine["identity"], self.scale
        c = session.view("combat")
        side = px(s, "square")
        if c["in_combat"]:
            for kind, squares, spend, back in (("action", c["action_squares"], "spend_actions", "return_action"),
                                               ("reaction", c["reaction_squares"], "spend_reaction", "return_reaction")):
                for n, spent in squares:
                    b = nk.Button(str(n) if kind == "action" else tr("lite.corner.reaction"), "square", look=lk.COUNT)
                    b.setObjectName("%s_spent" % kind if spent else "%s_square" % kind)
                    b.setProperty("spent", bool(spent))
                    b.setToolTip(tr("combat.square_return" if spent else "combat.square_spend"))
                    b.setFixedSize(side, side)
                    if kind == "reaction" and not spent:
                        b.clicked.connect(lambda _=False, at=b: block.open_reaction(at))
                    else:
                        b.clicked.connect(lambda _=False, was=spent, x=spend, y=back: block.run(y if was else x, n=1))
                    (self.squares if kind == "action" else self.reactions).append(b)
                    self.lay.addWidget(b)
            b = self.button("round", tr("fight.round", n=c["round"]), lambda: block.press("zero"), tr("combat.zero_hint") + "\n" + tr("lite.corner.round_tip"))
            b.asked.connect(lambda: self.end_card(b))
            b.mark = lk.TURN
            b.setFixedWidth(b.width() + lk.size(lk.BIG_SIGN))
        else:
            self.button("start", tr("combat.start"), lambda: block.press("combat"), "", "primary")
        now, m = nh.sl.texts(tr, session), c["morale"]
        for nid in (nh.MORALE, nh.PAIN):
            w = self.steps[nid] = Mini(self, lambda n, k=nid: ident.step(k, n), lambda at, k=nid: near(self.win, at, lambda: ident.press(k)))
            w.put(tr("state." + nid), now[nid][0], m["active"] if nid == nh.MORALE else True, nh.sl.tip(tr, session, nid, now[nid][0]))
            self.lay.addWidget(w)

    def button(self, key, text, do, tip="", kind=""):
        b = self.buttons[key] = nk.Button(text, "chip", kind)
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        b.setParent(self)
        b.ensurePolished()
        b.setFixedSize(b.fontMetrics().horizontalAdvance(text) + round(22 * self.scale), px(self.scale, "square"))
        self.lay.addWidget(b)
        return b

    def end_card(self, at):
        block, tr = self.engine["combat"], self.win.tr
        return nc.actions(self.win, at, tr("fight.round", n=self.session.view("combat")["round"]),
                          (("end", tr("combat.end"), lambda: block.press("combat")), ("log", tr("fight.button"), lambda: block.press("log"))))


# ------------------------------------------------------------------ the AC and the saves
class Defense(Part):
    KIND = "defense"

    def __init__(self, lite):
        super().__init__(lite)
        self.lay = QHBoxLayout(self)
        self.ac = Press(lambda: self.ac_card())
        inner = QHBoxLayout(self.ac)
        inner.setContentsMargins(0, 0, 0, 0)
        self.word, self.value = small(""), small("", True)
        nk.paint(self.value, "big", True)
        inner.addWidget(self.word)
        inner.addWidget(self.value)
        self.lay.addWidget(self.ac)
        self.saves = {}
        for k in SAVES:
            b = self.saves[k] = nk.Button("", "chip")
            b.tail_strong = True
            b.clicked.connect(lambda _=False, n=k: ns_number.throw(self.win, n, self.win.tr("number." + n)))
            b.asked.connect(lambda n=k, at=b: ns_number.open_card(self.win, n, at))
            self.lay.addWidget(b)

    def fill(self, tr, session):
        self.pads(self.lay, "resource_gap")
        cells, params = self.engine["ac_block"], self.engine["parameters"]
        self.word.setText(tr("ac.short"))
        self.value.setText(cells.ns[SB["ac_grid"][0][1]].value.full)
        self.ac.setToolTip(tr("lite.corner.ac_tip"))
        for k, b in self.saves.items():
            text = params.ns[k].value.full
            b.setText(tr("number." + k))
            b.short = tr("number.short." + k)
            b.tail = text
            wide, high = px(self.scale, "save")
            b.setFixedSize(wide if rr.mark(session, (k,)) is None else round(wide * 1.3), high)
            b.setToolTip(params.ns[k].toolTip())

    def ac_card(self):
        """All the sides (3 x 3) with their ladders, flat-footed and touch."""
        block, tr = self.engine["ac_block"], self.win.tr

        def fill(card):
            modes = "   ".join("%s %s" % (tr("ac.cell." + m), w.value.full) for m, w in block.mode_words.items())
            card.head(tr("ac.short"), modes)
            g = nk.Grid(3)
            g.set_scale(card.scale)
            for row in SB["ac_grid"]:
                for cid in row:
                    was = block.ns[cid]
                    c = nk.Cell(*([None] if cid == YOU else [lambda i=cid: (card.close(), near(self.win, self.ac, lambda: block.press(i, None)))]))
                    c.put(was.word.full, was.value.full)
                    nk.paint(c.word, "tone", "warn" if cid == YOU else "")
                    nk.paint(c, "shield", was.property("shield"))
                    c.setFixedHeight(nk.px(card.scale, "cell"))
                    if cid != YOU:
                        hc.copy(was, c)
                    card.buttons["ac:" + cid] = c
                    g.put(c)
            card.outer.addWidget(g)
            for m in block.mode_words:
                card.button(m, tr("ac.cell." + m), lambda k=m: near(self.win, self.ac, lambda: block.open_mode(k))).dress(lk.OPEN, lk.RIGHT)
        card = nc.show(self.win, fill, self.ac)
        card.least = nk.px(card.scale, "ac_block")
        card.fit()
        card.place(self.ac)
        return card


# ------------------------------------------------------------------ the class
class ClassRow(Part):
    """The stance and the cells of the class mechanism (ux4 V1): the same cells as in the block of the attacks."""
    KIND = "class"

    def __init__(self, lite):
        super().__init__(lite)
        self.setObjectName("lite_bare")
        self.lay = QHBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.grid, self.count = None, 0

    def fill(self, _tr, session):
        cp.drop_focus(self)
        nk.clear(self.lay)
        self.grid, self.count = class_cells(self.engine.attacks(), self.scale)
        if self.count:
            self.lay.addWidget(self.grid)

    def here(self):
        return bool(self.count)

    def region(self):
        out = QRegion()
        for w in self.grid.things if self.grid is not None else ():
            out += QRegion(w.geometry().translated(self.grid.pos()))
        return out


def class_cells(block, scale):
    """(a grid with the stance and the row of the class, how many columns it takes): Lite and the row over the wheel of the attacks."""
    session, tr = block.session, block._tr
    g = nk.Grid(cr.COLUMNS)
    if session is None or session.character is None or tr is None:
        return g, 0
    g.set_scale(scale)
    stance = mr.stance(session, tr)
    kept, block.scaled = (block.scaled, block.mechs), scale
    block.mechs = {}
    ncr.fill(block, g)
    rows, last = g.rows(), g.at % g.columns or (g.columns if g.at else 0)
    columns = g.columns if rows > 1 else last
    if stance is not None and not block.hidden("mech:" + stance.key):
        if last == g.columns or not rows:
            g.next_row()
        g.put(ncr.stance_lamp(block, stance))
        columns = max(columns, g.at % g.columns or g.columns)
    block.scaled, block.mechs = kept
    for c in range(g.columns):
        g.lay.setColumnStretch(c, 1 if c < columns else 0)
    g.setFixedWidth(max(1, columns * (px(scale, "class_cell") + nk.px(scale, "between_x")) - nk.px(scale, "between_x")))
    return g, columns


# ------------------------------------------------------------------ the creatures, the keys, the message
class Beast(Press):
    """118 px: the name, the HP, the thin bar."""

    def __init__(self, part, block, name):
        self.cid = block["head"]["id"]
        super().__init__(lambda: part.open(self))
        h, s, ac = block["head"], part.scale, cv.front_ac(part.win.tr, block)
        self.setAttribute(Qt.WA_StyledBackground)
        self.setObjectName("lite_beast")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(round(7 * s), round(2 * s), round(7 * s), round(4 * s))
        lay.setSpacing(1)
        row = QHBoxLayout()
        self.name, self.number = nk.Elided(name, "lite"), small(num.of(h["hp"], h["hp_max"]) + (nk.DOT + ac if ac else ""))
        self.name.setProperty("strong", True)
        nk.paint(self.number, "tone", "danger" if h["down"] else "")
        row.addWidget(self.name, 1)
        row.addWidget(self.number)
        lay.addLayout(row)
        self.bar = Bar("hp")
        self.bar.setFixedHeight(max(3, round(5 * s)))
        self.bar.put(h["hp"], h["hp_max"], part.lite.colors)
        lay.addWidget(self.bar)
        self.setFixedSize(*px(s, "beast"))


class Beasts(Row):
    KIND = "beasts"

    def fill(self, tr, _session):
        self.clear()
        found = self.win.creatures.found()
        for b, name in zip(found, short_names([b["head"]["name"] for b in found])):
            self.add(Beast(self, b, name)).setToolTip("%s\n%s" % (b["head"]["name"], tr("lite.corner.beast_tip")))

    def cell(self, cid):
        return next((w for w in self.things if w.cid == cid), None)

    def open(self, at):
        from wp.ui.lite_beast import open_card
        return open_card(self.lite, at.cid, at)

    def want(self, room):
        wide = px(self.scale, "beast")[0] + px(self.scale, "gap")
        return super().want(min(room, CORNERS["beasts_row"] * wide))


class Keys(Part):
    """"F2 Attacks   F3 ...": the wheels that have a key; a press opens the wheel."""
    KIND = "keys"

    def __init__(self, lite):
        super().__init__(lite)
        self.words = {}

    def fill(self, tr, session):
        cp.drop_focus(self)
        for w in self.words.values():
            w.hide()
            w.setParent(None)
            w.deleteLater()
        s, self.words = self.scale, {}
        wanted = kt.wanted(session, True, False)
        for m in rm.menus(session):
            key = wanted.get(kt.MENU + m["id"])
            if not key:
                continue
            w = self.words[m["id"]] = Press(lambda i=m["id"]: self.lite.mode.open_wheel(i))
            row = QHBoxLayout(w)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(max(1, round(4 * s)))
            cap = small(key)
            nk.paint(cap, "cap", True)
            row.addWidget(cap)
            name = tr("lite.corner.tabs") if m["source"] == "pages" else rm.menu_name(tr, m, session)
            said = small(name)
            said.setText(said.fontMetrics().elidedText(name, Qt.ElideRight, px(s, "key_name")))
            w.setToolTip(name)
            row.addWidget(said)
            w.setParent(self)
            w.show()

    def here(self):
        return bool(self.words)

    def want(self, room):
        """One row; more wheels than the room beside the AC holds: a second one."""
        fresh(self)
        s = self.scale
        pad, gap = px(s, "pad_x"), px(s, "resource_gap")
        x, y, high, most = pad, 1, 0, 0
        for w in self.words.values():
            size = w.sizeHint()
            if x > pad and x + size.width() + pad > room:
                x, y, high = pad, y + high + 1, 0
            w.setGeometry(x, y, size.width(), size.height())
            x, high = x + size.width() + gap, max(high, size.height())
            most = max(most, x - gap + pad)
        return most, y + high + 2
