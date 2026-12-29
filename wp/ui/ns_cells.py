"""The AC and the saves with the parameters on the new main screen (package 94 B.4, B.5): two blocks of 3 x 3 cells, 37 px high.

AC: "flat-footed" and "touch" in a column of their own at the right; the three upper cells show "18 / 20" = the usual one / with a parry, the others
one number; no names of the sides; the middle = the hero and where he looks. A press of either button = the card of the number, the
hover = the ladder of the enemy's rolls.
Parameters: what is thrown (saves, initiative, CMB) by the left button, marked by its border; everything else opens its card; the
right button = the card always. A number with conditions has a star: its card has them as buttons."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget

from wp.app import ladder_text as lt
from wp.app import number_tips as nt
from wp.app import quick_cells as qc
from wp.app import roll_read as rr
from wp.ui import hover_card as hc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_number
from wp.ui import params_logic as pl
from wp.ui import quick_drag
from wp.ui.screen_blocks import SB, SPEED, STAR, AcBlock, ParametersBlock
from wp.ui.sources_dialog import open_sources

COLUMNS = 3
ROWS = (("fort", "ref", "will"), ("initiative", "cmb", "cmd"), ("attack_melee", "attack_ranged", SPEED))
MELEE, PARRY = "melee", "melee_parry"
YOU, LOOK = SB["ac_you"], "\u25b2"
MODES = ("flat_footed", "touch")


class _Cells:
    """What both blocks share: the title row and the grid of equal cells."""

    def dress(self, ids, press):
        self.old = nk.store(self)
        self.switch, self.switch_names = {}, ()
        self.head_row = QWidget()
        self.head_line = QHBoxLayout(self.head_row)
        self.head_line.setContentsMargins(0, 0, 0, 0)
        self.words = nk.label("", "title")
        self.head_line.addWidget(self.words, 1)
        self.box.addWidget(self.head_row)
        self.board = nk.Grid(COLUMNS)
        self.ns = {}
        for nid in ids:
            cell = self.ns[nid] = nk.Cell(lambda n=nid: press(n, Qt.LeftButton), lambda n=nid: press(n, Qt.RightButton))
            self.board.put(cell)
        self.box.addWidget(self.board)
        self.box.addStretch(1)

    def set_scale(self, scale, tight=False):
        nk.margins(self.box, scale)
        self.box.setSpacing(max(1, round(3 * scale)))
        self.head_row.setFixedHeight(nk.px(scale, "title"))
        self.head_line.setSpacing(max(1, round(4 * scale)))
        self.board.set_scale(scale)
        for c in self.ns.values():
            c.setFixedHeight(nk.px(scale, "cell_tight" if tight else "cell"))
        self.stale = True

    def set_gap(self, _gap):
        self.set_scale(self.scale)

    def set_switch(self, names, pick, choose=None):
        """A small window: both blocks share one place, the title row carries the switch."""
        if names != self.switch_names:
            self.switch_names = names
            for b in self.switch.values():
                self.head_line.removeWidget(b)
                b.hide()
                b.deleteLater()
            self.switch = {}
            for i, (bid, text) in enumerate(names):
                b = self.switch[bid] = switch_button(text)
                b.setCheckable(True)
                b.clicked.connect(lambda _=False, k=bid: choose(k))
                self.head_line.insertWidget(i, b)
            self.words.setVisible(not names)
            self.head_line.setAlignment(Qt.AlignLeft if names else Qt.Alignment())
            self.stale = True
        for bid, b in self.switch.items():
            b.setChecked(bid == pick)


def switch_button(text):
    b = nk.Button(text, "small")
    b.dress(lk.PICK)
    b.setFixedWidth(b.fontMetrics().horizontalAdvance(text) + 6 * nk.AIR)
    return b


class NewAc(_Cells, AcBlock):
    def __init__(self, pid, item, shell):
        AcBlock.__init__(self, pid, item, shell)
        self.dress([c for row in SB["ac_grid"] for c in row], self.press)
        self.mode_words = {m: nk.Cell(lambda m=m: self.open_mode(m)) for m in MODES}      # a column of its own at the right (R4)
        self.pair, self.side = QHBoxLayout(), QVBoxLayout()
        at = self.box.indexOf(self.board)
        self.box.removeWidget(self.board)
        self.box.insertLayout(at, self.pair)
        self.pair.addWidget(self.board, 1)
        self.pair.addLayout(self.side)
        for w in self.mode_words.values():
            self.side.addWidget(w)
        self.ns[YOU].setCursor(Qt.ArrowCursor)
        self.ns[YOU].setProperty("you", True)

    def press(self, cid, _button):
        return None if cid == YOU or self.win is None else open_sources(self.win, "ac:" + cid, self.ns[cid])

    def open_mode(self, mode):
        if self.win is None or self.defense is None:
            return None
        return open_sources(self.win, self.mode_number(mode), self.mode_words[mode])

    def _show(self):
        super()._show()
        if self._tr is None or self.defense is None:
            return
        tr, d = self._tr, self.defense
        self.words.setText(tr("ac.short"))
        modes, sides = dict(d.get("modes", {})), dict(d.get("ladders", {}))
        flat = sides.get(dict(d.get("mode_cells", {})).get("flat_footed"))
        parts = {"flat_footed": flat[0] if flat else None, "touch": d.get("touch_parts")}
        for m, w in self.mode_words.items():
            w.put(tr("ac.cell." + m), modes.get(m, ""))
            if parts[m] is not None:
                hc.attach(w, lt.side(tr, tr("ladder.name." + m), parts[m]), self)
        info = pl.ac_cells(d, SB["ac_grid"], YOU)
        labels, situational = dict(d.get("cell_labels", {})), dict(getattr(self, "situational", {}) or {})
        for cid, cell in self.ns.items():
            if cid == YOU:
                side = d.get("shield_side") or ""
                cell.put(LOOK, tr("ac.you"))
                nk.paint(cell.word, "tone", "warn")
                cell.setToolTip(tr("ac.shield_side." + side) if side else "")
                continue
            if cid not in info:
                continue
            one = dict(d["cells"])[cid]
            usual, parry = pl.variant(one, MELEE), pl.variant(one, PARRY)
            rows = situational.get("ac:" + cid, ())
            text = str(usual)
            if parry != usual and cid in SB["ac_grid"][0]:
                text = "%s / %s" % (usual, parry)
            cell.put("", text + (STAR if rows else ""))
            nk.paint(cell, "shield", bool(info[cid][3]))
            notes = [tr("situational.line", value=pl.signed(v), text=t) for v, t, _s in rows]
            name = tr(labels.get(cid, "ac_cell." + cid))
            hc.attach(cell, lt.side(tr, name, *sides[cid], notes=notes) if cid in sides else None, self)
            cell.setAccessibleName("%s %s" % (name, text))
        self.set_scale(self.scale, getattr(self, "tight", False))

    def set_scale(self, scale, tight=False):
        self.tight = tight
        super().set_scale(scale, tight)
        gap, cell = nk.px(scale, "between_y"), nk.px(scale, "cell_tight" if tight else "cell")
        self.pair.setSpacing(nk.px(scale, "ac_side_gap"))
        self.side.setSpacing(gap)
        for w in self.mode_words.values():
            w.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            w.setFixedSize(nk.px(scale, "ac_side"), (3 * cell + 2 * gap - gap) // 2)


class NewParameters(_Cells, ParametersBlock):
    def __init__(self, pid, item, shell):
        ParametersBlock.__init__(self, pid, item, shell)
        own = item.get("cells")
        self.dress([n for row in (own or ROWS) for n in row], self.press)

    def attach(self, win):
        super().attach(win)
        for nid, cell in self.ns.items():
            if nid in qc.NUMBERS:
                quick_drag.source(win, cell, lambda _pos, n=nid: quick_drag.cells(win, qc.BONUS, n), menu=False)

    def press(self, nid, button):
        """Left = the throw, where there is one; right = the card."""
        if self.win is None or self.session is None or self.session.character is None:
            return None
        if button == Qt.LeftButton and ns_number.throws(nid):
            return ns_number.throw(self.win, nid, self.win.tr("number." + nid))
        return open_sources(self.win, nid, self.ns[nid])

    def _show(self):
        super()._show()
        if self._tr is None or self.sheet is None or self.session is None:
            return
        tr = self._tr
        self.words.setText(tr("params.title"))
        situational = dict(getattr(self, "situational", {}) or {})
        for nid, cell in self.ns.items():
            text, style = pl.number_of(self.sheet, self.items, nid)
            if isinstance(text, tuple):
                text = tr(text[0], values=text[1])
            rows = situational.get(nid, ())
            text = rr.tail(self.session, (nid,), text) if ns_number.throws(nid) else text
            cell.put(tr("number.short." + nid) + (STAR if rows else ""), text, "warn" if style == pl.OVER else "")
            nk.paint(cell, "look", lk.ACT if ns_number.throws(nid) else None)
            moves = nt.move_lines(tr, self.sheet) if nid == SPEED else ()
            tip = [nt.tip(tr, self.session, nid, str(text), moves)]
            tip += [tr("situational.line", value=pl.signed(v), text=t) for v, t, _s in rows]
            tip += [tr("card.left_throws")] * ns_number.throws(nid)
            cell.setToolTip("\n".join(tip))
        self.set_scale(self.scale, getattr(self, "tight", False))

    def set_scale(self, scale, tight=False):
        self.tight = tight
        super().set_scale(scale, tight)
