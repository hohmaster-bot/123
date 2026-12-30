"""The header of the new main screen (package 94 B.2), one row of 58 px: the portrait, the name with "class, level, race" and the bar
of the experience, six abilities ("Str +2" over "14"), morale, pain, trauma with arrows, the weight, the round, the button of the
sheet. Its two blocks of the layout profile are those of the former header (their data and commands are used)."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget

from wp.i18n import numbers as num
from wp.ui import skins
from wp.ui.skins.sheet import Sheet
from wp.ui import header_block as hb
from wp.ui import ns_amount as na
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import vulnerable
from wp.ui.ns_face import Face
from wp.ui import state_line as sl
from wp.ui import tube as tb
from wp.ui import xp_window

from wp.ui.number_click import open_number
from wp.ui.score_cell import tone
from wp.ui.sources_dialog import open_sources
from wp.ui import components as cp

MORALE, PAIN, OT, VULNERABLE, COMFORT = "morale", "pain", "ot", "vulnerability", "comfort"
STEPS = (MORALE, PAIN, OT, VULNERABLE, COMFORT)
PCT = 100.0
FRAME = 30                             # px at 100 %: the frame of the comfort
MAX_XP = 9999


class XpBar(QWidget):
    """The bar of the experience with its words in it: a plate under the words keeps them readable on both parts."""

    def __init__(self, press):
        super().__init__()
        self.press, self.part, self.words, self.colors = press, 0.0, "", {}
        self.setCursor(Qt.PointingHandCursor)

    def put(self, words, percent, colors):
        self.words, self.part, self.colors = words, max(0.0, min(1.0, percent / PCT)), colors
        self.setAccessibleName(words)
        self.update()

    def text(self):
        return self.words

    def paintEvent(self, _event):
        if not self.colors:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        if skins.now() is not None:
            return self._skin(p, r)
        radius = float(self.colors.get("radius", tb.RADIUS) or 0)
        path = QPainterPath()
        path.addRoundedRect(r, radius, radius)
        p.setClipPath(path)
        p.fillRect(r, tb.color(self.colors["background"]))
        fill = QRectF(r.x(), r.y(), r.width() * self.part, r.height())
        p.fillRect(fill, tb.color(self.colors["accent"]))
        f = self.font()
        f.setPixelSize(int(self.colors["font_caption"]))
        p.setFont(f)
        for box, ink in ((fill, "accent_text"), (r.adjusted(fill.width(), 0, 0, 0), "text")):
            p.save()
            p.setClipRect(box, Qt.IntersectClip)
            p.setPen(tb.color(self.colors[ink]))
            p.drawText(r, Qt.AlignCenter, p.fontMetrics().elidedText(self.words, Qt.ElideRight, int(r.width())))
            p.restore()
        p.setClipping(False)
        p.setPen(QPen(tb.color(self.colors["control_outline"]), 1))
        p.drawRoundedRect(r, radius, radius)

    def _skin(self, p, r):
        look = skins.now()
        look.bar(p, r, self.part, "xp_fill", words=True)
        f = self.font()
        f.setPixelSize(int(self.colors["font_caption"]))
        p.setFont(f)
        p.setPen(look.q("text"))
        p.drawText(r, Qt.AlignCenter, p.fontMetrics().elidedText(self.words, Qt.ElideRight, int(r.width() - r.height())))
        p.end()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if event.button() in (Qt.LeftButton, Qt.RightButton):
            self.press()


class StepCell(QFrame):
    """A word over a number between two arrows; the word and the number open what they stand for."""

    def __init__(self, nid, step, press):
        super().__init__()
        self.nid, self.press = nid, press
        self.setProperty("ns", "cell")
        self.setCursor(Qt.PointingHandCursor)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 1, 0, 1)
        lay.setSpacing(0)
        self.word = nk.CellWord("", "word")
        self.word.setAlignment(Qt.AlignCenter)
        self.stepper = nk.Stepper(lambda n: step(nid, n))
        if nid == COMFORT:                             # package 101, B6: an important number stands in a frame
            nk.paint(nk.paint(self.stepper.value, "tight", True), "ns", "framed")
        lay.addStretch(1)
        lay.addWidget(self.word)
        lay.addWidget(self.stepper, 0, Qt.AlignHCenter)
        lay.addStretch(1)

    def put(self, word, value, tone_, may, tip, most=False):
        self.word.put(word)
        self.stepper.put(value, tone_)
        for b in (self.stepper.minus, self.stepper.plus):
            cp.grey(b, may, "no_fight")
        if most:
            self.stepper.plus.setEnabled(False)
        self.setToolTip(tip)

    def text(self):
        return "%s %s" % (self.word.full, self.stepper.value.text())

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if event.button() in (Qt.LeftButton, Qt.RightButton):
            self.press(self.nid, event.button())

    def paintEvent(self, event):
        if not nk.cell_skin(self):
            super().paintEvent(event)


class NewIdentity(hb.IdentityBlock):
    """Everything of the header but the experience."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.hidden_parts = nk.store(self)
        self.hidden_parts.setParent(self)
        self.head = QWidget()
        self.lay = QHBoxLayout(self.head)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.face = Face(self)
        self.names = QWidget()
        self.col = QVBoxLayout(self.names)
        self.col.setContentsMargins(0, 0, 0, 0)
        self.col.setSpacing(0)
        self.hero, self.words = nk.Elided("", "title"), nk.Elided("", "word")
        self.hero.setProperty("hero", True)                    # package 97: a name is never written in the letters of the titles
        self.col.addWidget(self.hero)
        self.col.addWidget(self.words)
        self.lay.addWidget(self.face)
        self.lay.addWidget(self.names)
        self.cells = {}
        self.steps = {n: StepCell(n, self.step, self.press) for n in STEPS}
        self.load = nk.Cell(lambda: self.press("load"), lambda: self.press("load"))
        self.round = nk.Cell()
        for w in list(self.steps.values()) + [self.load, self.round]:
            self.lay.addWidget(w)
        self.box.addWidget(self.head)
        self.scale_now, self.tight = 1.0, False

    def _cell(self, a):
        if a not in self.cells:
            c = self.cells[a] = nk.Cell(lambda: self.open_ability(a), lambda: self.open_ability(a))
            self.lay.insertWidget(1 + len(self.cells), c)
        return self.cells[a]

    def open_ability(self, a):
        return open_sources(self.win, "ability:" + a, self.cells.get(a))

    def run(self, command, **params):
        block = self.win.blocks.get("resources") or self.win.blocks.get("combat")
        return block.run(command, **params)

    def step(self, nid, n):
        if nid == MORALE:
            return self.run("set_morale", delta=n)
        if nid == COMFORT:
            return self.win.blocks["resources"].press(COMFORT, "plus" if n > 0 else "minus")
        if nid == VULNERABLE:
            return vulnerable.step(self, n)
        return self.run("change_state", resource=nid, delta=n)

    def press(self, nid, button=Qt.LeftButton):
        if self.win is None or self.session.character is None:
            return None
        if nid == OT and button == Qt.LeftButton:
            return open_number(self.win, OT)
        if nid == MORALE:
            return self.morale_card()
        if nid == VULNERABLE:
            return vulnerable.card(self, self.steps[nid])
        if nid == COMFORT:
            return self.win.blocks["resources"].open_card(COMFORT, self.steps[nid])
        return open_sources(self.win, nid, self.steps.get(nid, self.load))

    def morale_card(self):
        """The morale: the scale, what the rolls get, "Set..."."""
        win, tr = self.win, self.win.tr
        run = self.run

        def fill(card):
            m = win.session.view("combat")["morale"]
            card.head(tr("state.morale"), num.signed(m["bonus"]))
            card.row(tr("card.scale"), num.signed(m["scale"]))
            for r in win.session.view("sources", number=MORALE)["rows"]:
                if r["value"]:
                    from wp.app import number_tips as nt
                    card.row(nt.row_name(tr, win.session, r), num.signed(r["value"]))
            card.note(tr("card.morale_words", d=m["divisor"]))
            if not m["active"]:
                card.note(tr("state.morale_out"))
            card.rule()
            card.button("set", tr("pressure.set"), lambda: sl.ask_morale(win, run), enabled=m["active"])
        return nc.show(win, fill, self.steps[MORALE])

    def _show(self):
        super()._show()
        if self._tr is None or self._sheet is None or self.session is None or self.session.character is None:
            return
        tr, sh, s = self._tr, self._sheet, self.session
        self.face.show_data(tr, s, sh.get("name", ""))
        self.hero.put(sh.get("name", ""))
        self.words.put(nk.DOT.join(x for x in (self.klass.text(), self.level.text(), self.race.text()) if x))
        table = sh.get("ability_table") or {}
        for a, old in self.ability.cells.items():
            c, row = self._cell(a), table[a]
            c.put("%s %s" % (old.caption.text(), num.signed(int(row["mod"])) if row["mod"] else "+0"), int(row["current"]),
                  row["mark"])
            c.word.short = c.word.full.replace(" ", "")      # a narrow window: the same without the gap
            c.word._fit()
            c.setToolTip(old.toolTip())
        now, fight = sl.texts(tr, s), s.view("combat")
        n, comfort = vulnerable.count(s), s.view("resources")[COMFORT]
        self.steps[VULNERABLE].word.short = tr("state.vulnerability.tight")
        self.steps[VULNERABLE].put(tr("state.vulnerability"), n, "bad" if n else "", True, tr("state.vulnerability_tip"), n >= vulnerable.most(s))
        self.steps[VULNERABLE].stepper.minus.setEnabled(n > 0)
        over = int(comfort["current"]) > int(comfort["max"])               # package 101, A2: above the maximum is allowed, red and said
        self.steps[COMFORT].put(tr("resource.comfort"), int(comfort["current"]), "bad" if over else "", True,
                                tr("state.comfort_over" if over else "state.comfort_tip", now=int(comfort["current"]), max=int(comfort["max"])))
        self.steps[COMFORT].stepper.minus.setEnabled(comfort["current"] > 0)
        for nid in STEPS[:3]:
            cell = self.steps[nid]
            text = now[nid][0]
            may = fight["morale"]["active"] if nid == MORALE else True
            cell.put(tr("state." + nid), text, tone(nid, text), may, sl.tip(tr, s, nid, text))
        have, most, cat, _light = sl.load_of(s)
        self.load.put(tr("state.load"), tr("ns.load_of", have=have, max=most), "warn" if cat == sl.pl.OVER else "")
        self.load.value.short = "%d/%d" % (have, most)
        self.load.value._fit()
        self.load.setToolTip(sl.tip(tr, s, "load", now["load"][0]))
        self.round.put(tr("state.round"), fight["round"] if fight["in_combat"] else nk.DOT.strip())
        self.round.setToolTip(tr("combat.round", n=fight["round"]) if fight["in_combat"] else tr("combat.out"))
        self.set_scale(self.scale_now)

    def set_scale(self, scale):
        self.scale_now = scale
        self.lay.setSpacing(nk.px(scale, "grid" if self.tight else "between_x"))
        side = nk.px(scale, "portrait")
        self.face.setFixedSize(side, side)
        self.face.setVisible(not self.tight)               # a narrow window: the numbers need the place of the picture
        self.names.setFixedWidth(nk.px(scale, "name_narrow" if self.tight else "name"))
        high = nk.px(scale, "header_cell")
        for c in list(self.cells.values()) + list(self.steps.values()) + [self.load, self.round]:
            c.setFixedHeight(high)
        for c in self.steps.values():
            c.stepper.set_scale(scale, least=20, near=self.tight)
            if c.nid == COMFORT:
                c.stepper.value.setFixedWidth(round(FRAME * scale))         # its frame is as wide in every style
            c.word.setFixedHeight(round(nk.WORD_LINE * scale))          # package 97: as high in every font
        self.steps[COMFORT].setVisible(not self.tight)
        fixed = {self.load: "load_w", self.round: "round_w"} if not self.tight else {}
        fixed.update({c: "step_w" for c in self.steps.values()} if not self.tight else {})
        for w, name in fixed.items():
            w.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            w.setFixedWidth(nk.px(scale, name))
        if self.tight:
            for w in [self.load, self.round]:
                w.setMinimumWidth(1)
                w.setMaximumWidth(16777215)
                w.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            for w in self.steps.values():
                w.setMinimumWidth(0)
                w.setMaximumWidth(16777215)
                w.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        for i in range(self.lay.count()):
            w = self.lay.itemAt(i).widget()
            still = (self.face, self.names) + tuple(fixed) + (tuple(self.steps.values()) if self.tight else ())
            self.lay.setStretch(i, 0 if w in still else 15 if w is self.load else 12 if w is self.round else 10)


class NewExperience(hb.ExperienceStrip):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.hidden_parts = nk.store(self)
        self.xp_bar = XpBar(self.open_xp)
        self.sheet = nk.Button("", "b", look=lk.OPEN)
        self.sheet.sign = ""                   # package 100: the word fills the button, the drawing has no arrow
        self.sheet.clicked.connect(self.open_sheet)
        self.lite = nk.Button("", "b", look=lk.OPEN)              # package 101, B4
        self.lite.sign = ""
        self.lite.clicked.connect(lambda _=False: __import__("wp.ui.lite_mode", fromlist=["x"]).of(self.win).enter())
        two = self.two = QHBoxLayout()
        two.setContentsMargins(0, 0, 0, 0)
        two.addWidget(self.lite)
        two.addWidget(self.sheet)
        self.box.addLayout(two)

    def _show(self):
        super()._show()
        if self._tr is None or self._xp is None:
            return
        xp, tr = self._xp, self._tr
        goal, up = xp.get("next_level_at"), xp.get("can_level_up")
        words = tr("xp.bar", total=xp["total"], goal=goal) if goal else tr("xp.bar_last", total=xp["total"])
        colors = getattr(self.win, "tokens", {}) if self.win is not None else {}
        self.xp_bar.put(tr("xp.bar_up") if up else words, float(xp.get("progress_pct") or 0), colors)
        self.xp_bar.setToolTip(tr("xp.add_tip", total=xp["total"], goal=goal))
        self.sheet.setText(tr("layout.sheet_short"))
        self.sheet.setToolTip(tr("header.sheet_hint"))
        self.lite.setText(tr("ns.lite"))
        self.lite.setToolTip(tr("ns.lite_tip"))

    def apply_look(self, colors, scale, session):
        self._show()

    def open_xp(self):
        """A small field: plus, minus, set; the level, and everything received (the window of before)."""
        win, tr = self.win, self.win.tr

        def amount(how, n):
            n = min(MAX_XP, n)
            n = {na.LESS: -n, na.MORE: n}.get(how, n - win.session.view("training")["experience"]["total"])
            return win.session.dispatch("add_experience", amount=n) if n else None

        def fill(card):
            xp = win.session.view("training")["experience"]
            card.head(tr("card.experience"), num.of(xp["total"], xp["next_level_at"]) if xp["next_level_at"] else xp["total"])
            na.put(card, {na.LESS: "\u2212", na.MORE: "+", na.SET: tr("card.set")}, amount, na.MORE, "+100", {na.LESS: "minus", na.MORE: "plus"})
            if xp.get("can_level_up"):
                card.button("level", tr("levelup.button"), self.level_up, kind="primary")
            card.button("list", tr("xp.received"), lambda: xp_window.open_window(win))
        return nc.show(win, fill, self.xp_bar)


class NewHeader(Sheet):
    def __init__(self):
        super().__init__()
        self.setObjectName("strip")
        self.row = QHBoxLayout(self)
        self.identity, self.xp, self.narrowest = None, None, False
        self.state, self.mode, self.scale, self.stacked = hb.HEADER, hb.SIX, 1.0, False

    def add(self, block):
        if isinstance(block, NewIdentity):
            self.identity = block
            self.row.insertWidget(0, block, 1)
        else:
            self.xp = block
            self.row.addWidget(block)
        if self.identity is not None and self.xp is not None:
            self.identity.col.addWidget(self.xp.xp_bar)

    def set_gap(self, _gap):
        self.set_scale(self.scale)

    def set_scale(self, scale):
        self.scale = scale
        nk.margins(self.row, scale, "pad_x", "row_gap")
        x = nk.px(scale, "pad_x")
        self.row.setContentsMargins(0, 0, x, 0)            # the portrait stands at the edge; the cells are lower than the row
        self.row.setSpacing(nk.px(scale, "between_x"))
        for b in (self.identity, self.xp):
            if b is not None:
                b.box.setContentsMargins(0, 0, 0, 0)
                b.box.setSpacing(0)
        if self.identity is not None:
            self.identity.set_scale(scale)
        if self.xp is not None:
            self.xp.two.setSpacing(nk.px(scale, "between_x"))
            both = not self.narrowest
            self.xp.lite.setVisible(both)
            self.xp.setFixedWidth(nk.px(scale, "sheet") + (nk.px(scale, "lite") + nk.px(scale, "between_x") if both else 0))
            for b, name in ((self.xp.lite, "lite"), (self.xp.sheet, "sheet")):
                b.setFixedWidth(nk.px(scale, name))
            self.xp.lite.setFixedHeight(nk.px(scale, "header_cell"))
            nk.paint(self.xp.lite, "tall", True)
            self.xp.sheet.setFixedHeight(nk.px(scale, "header_cell"))
            nk.paint(self.xp.sheet, "tall", True)
            self.xp.xp_bar.setFixedHeight(nk.px(scale, "xp"))

    def least_width(self):
        return 0

    def plan(self, width, _modes):
        if self.identity is not None:
            self.identity.tight = width < nk.px(self.scale, "header_tight")
        self.narrowest = width < nk.px(self.scale, "lite_from")               # no room for "Lite" beside "Sheet": it stays in the menu "View"
        self.set_scale(self.scale)
        return nk.px(self.scale, "header")


