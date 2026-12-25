"""The Parameters block and the AC block of the Classic window (package 34, Phase 5 step 3; UI_WISHES "Classic screen
v2" point 7). Both are separate blocks of the layout profile on one row of the middle column (window regions).

Parameters: a 3x3 grid (rows from the layout item's "cells" or data/screen_blocks.json): melee, ranged, initiative /
CMB, CMD, speed (package 70: the load is in the header) / Fort, Ref, Will. AC: the 3x3 zones (cell 5 = you):
the primary variant large, the secondary small, the zone label; a cell where the held shield counts gets the
shield border (token ac_shield) and the shield mark; the title line shows flat-footed and touch (reference). In a narrow
window the two share one place: the title line carries the switch "AC | Parameters" (Board.choose).
A click on any number opens the Sources dialog (sources_dialog.py): read-only, or editable in the editor mode.
Reads only session.view(...); never changes the character itself (D25).
"""
import io
import json
import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import ladder_text as lt
from wp.app import number_tips as nt
from wp.ui import params_logic as pl
from wp.app import quick_cells as qc
from wp.ui import components as cp
from wp.ui.blocks import Block
from wp.ui.flow_layout import FlowLayout
from wp.ui import roll_copy as rc
from wp.ui import quick_drag
from wp.ui.roll_copy import SAVES
from wp.ui.score_cell import ScoreCell
from wp.ui.sources_dialog import open_sources

CELL_PAD = 2                           # px inside a number cell (UI, not a rule)
SPEED = "speed"
STAR = " *"                            # the mark of a cell with situational bonuses (package 36)
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "screen_blocks.json")


def load(path=DATA):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


SB = load()


def _repolish(w, name):
    if w.objectName() != name:
        w.setObjectName(name)
        w.style().unpolish(w)
        w.style().polish(w)


class Cell(QFrame):
    """A clickable number cell: caption (small), value (medium or large), note (small)."""

    def __init__(self, nid, on_click, level="working"):
        super().__init__()
        self.nid, self.on_click = nid, on_click
        self.setObjectName("cell")
        self.setCursor(Qt.PointingHandCursor)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(CELL_PAD, CELL_PAD, CELL_PAD, CELL_PAD)
        lay.setSpacing(0)
        self.caption = QLabel()
        self.caption.setObjectName("muted")
        self.caption.setAlignment(Qt.AlignCenter)
        self.value = QLabel()
        self.value.setObjectName(SB["levels"][level])
        self.value.setAlignment(Qt.AlignCenter)
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setAlignment(Qt.AlignCenter)
        self.note.setWordWrap(True)
        lay.addWidget(self.caption)
        lay.addWidget(self.value, 1)           # the number in the middle of the place that is left (design 10.2)
        lay.addWidget(self.note)

    def set_note(self, text):
        """An empty note takes no place."""
        self.note.setText(text)
        self.note.setVisible(bool(text))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.on_click(self.nid)
        super().mouseReleaseEvent(event)

    def set_situational(self, rows, tr, base_tip="", tail=""):
        """Package 36 (decision 8): a star on the caption and the situational bonuses on hover (never in the total).
        tail: more lines under them (package 81 B: the ladder of the enemy's rolls against a side of the AC)."""
        lines = [tr("situational.line", value=pl.signed(v), text=t) for v, t, _src in rows]
        if rows and not self.caption.text().endswith(STAR):
            self.caption.setText(self.caption.text() + STAR)
        self.setToolTip("\n".join(([base_tip] if base_tip else []) + lines + ([tail] if tail else [])))


class GridBlock(Block):
    """A block of cells: one title line (the title or the switch, a note on the right), then the grid."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.box.removeWidget(self.title)
        self.head = FlowLayout()
        self.head.addWidget(self.title)
        self.box.addLayout(self.head)
        self.modes = QLabel()
        self.modes.setObjectName("ac_modes")      # package 83 A2: larger than a note, the same row
        self.modes.hide()
        self.head.addWidget(self.modes)
        self.switch, self.switch_names = {}, ()

    def set_gap(self, gap):
        super().set_gap(gap)
        self.grid.setSpacing(max(1, gap // 2))

    def set_switch(self, names, pick, choose=None):
        """names = ((block id, text), ...): the buttons in the place of the title; () = the title again."""
        if names != self.switch_names:
            self.switch_names = names
            for b in self.switch.values():
                self.head.removeWidget(b)
                b.hide()
                b.hide()
                b.setParent(None)
                b.deleteLater()
            self.switch = {}
            for i, (bid, text) in enumerate(names):
                b = self.switch[bid] = cp.kind(QPushButton(text, self), "segment")
                b.setCheckable(True)
                b.clicked.connect(lambda _=False, k=bid: choose(k))
                self.head.insertWidget(i, b)
                b.show()
            self.title.setVisible(not names)
            self.stale = True
        for bid, b in self.switch.items():
            b.setChecked(bid == pick)


class ParametersBlock(GridBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.grid = QGridLayout()
        self.box.addLayout(self.grid, 1)
        self.cells = {}
        for r, row in enumerate(pl.cells_of(item, SB["parameters"])):
            for c, nid in enumerate(row):
                cell = Cell(nid, self.open_sources)
                self.cells[nid] = cell
                self.grid.addWidget(cell, r, c)
        self._tr, self.sheet, self.items, self.session = None, None, None, None

    def open_sources(self, nid):
        return open_sources(self.win, nid) if self.win is not None else None

    def attach(self, win):
        super().attach(win)
        for nid, cell in self.cells.items():
            if nid in SAVES:               # package 79b E: the right mouse button copies the roll of a save
                rc.context(win, cell, (("roll.copy", lambda n=nid: rc.copy_check(win, n, win.tr("number." + n))),))
            if nid in qc.NUMBERS:              # package 87B: into the quick panel
                quick_drag.source(win, cell, lambda _pos, n=nid: quick_drag.cells(win, qc.BONUS, n))

    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        if session.character is None:
            return
        self.session = session                 # package 59 (GP28): the hovers read the Sources view
        self.sheet, self.items = session.view("sheet"), session.view("items")
        self.situational = session.view("situational")
        self._show()

    def _show(self):
        if self._tr is None or self.sheet is None:
            return
        tr = self._tr
        for nid, cell in self.cells.items():
            cell.caption.setText(tr("number." + nid))
            text, style = pl.number_of(self.sheet, self.items, nid)
            if isinstance(text, tuple):            # the load: "40 of X" + the category
                key, values, cat = text
                cell.value.setText(tr(key, values=values))
                cell.set_note(tr(cat))
            else:
                cell.value.setText(text)
                src = self.sheet[nid].get("weapon") if nid.startswith("attack_") else ""
                cell.set_note(src or "")
            _repolish(cell.value, "overload" if style == pl.OVER else SB["levels"]["working"])
            _repolish(cell.note, "overload" if style == pl.OVER else "muted")
            moves = nt.move_lines(tr, self.sheet) if nid == SPEED else ()
            base_tip = nt.tip(tr, self.session, nid, cell.value.text(), moves) if self.session is not None else ""
            cell.set_situational(dict(getattr(self, "situational", {}) or {}).get(nid, ()), tr, base_tip)


class ModesLine(QWidget):
    """'flat-footed 10, touch 10' beside the title of the AC (package 84): each with its number as the sides have
    theirs, its own hover and its sources on a click."""
    MODES = ("flat_footed", "touch")

    def __init__(self, on_click):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.cells = {m: ScoreCell(m, lambda nid, button: on_click(nid)) for m in self.MODES}
        for cell in self.cells.values():
            lay.addWidget(cell)
        self._text = ""

    def show_values(self, tr, values):
        for mode, cell in self.cells.items():
            cell.put(tr("ladder.name." + mode), str(values.get(mode, "")), False)
        self._text = tr("ac.modes", flat=values.get("flat_footed", ""), touch=values.get("touch", ""))

    def text(self):
        return self._text


class AcBlock(GridBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.head.removeWidget(self.modes)
        self.modes.hide()
        self.modes.setParent(None)
        self.modes = ModesLine(self.open_mode)
        self.head.addWidget(self.modes)
        self.grid = QGridLayout()
        self.box.addLayout(self.grid, 1)
        self.cells = {}
        for r, row in enumerate(SB["ac_grid"]):
            for c, cid in enumerate(row):
                cell = Cell("ac:" + cid, self.open_sources, level="critical")
                if cid == SB["ac_you"]:
                    cell.setCursor(Qt.ArrowCursor)
                self.cells[cid] = cell
                self.grid.addWidget(cell, r, c)
        self._tr, self.defense, self.session = None, None, None

    def open_sources(self, nid):
        if nid == "ac:" + SB["ac_you"] or self.win is None:
            return None
        return open_sources(self.win, nid)

    def mode_number(self, mode):
        """The Sources number behind 'flat-footed' / 'touch'."""
        if mode == "touch":
            return "sheet:touch"
        return "ac:" + dict((self.defense or {}).get("mode_cells", {})).get(mode, "")

    def parts_of(self, number, value, name):
        """The number's sources as a hover, without the line about the click."""
        if self.session is None:
            return ""
        return "\n".join(nt.tip(self._tr, self.session, number, str(value), name=name).split("\n")[:-1])

    def open_mode(self, mode):
        if self.win is None or self.defense is None:
            return None
        return open_sources(self.win, self.mode_number(mode))

    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        if session.character is not None:
            self.session = session
            self.defense = session.view("defense")
            self.situational = session.view("situational")
        self._show()

    def shield_cells(self):
        return sorted(c for c, cell in self.cells.items() if cell.objectName() == "shield_cell")

    def _show(self):
        if self._tr is None or self.defense is None:
            return
        tr, d = self._tr, self.defense
        info = pl.ac_cells(d, SB["ac_grid"], SB["ac_you"])
        modes = dict(d.get("modes", {}))
        self.modes.show_values(tr, modes)
        ladders = dict(d.get("ladders", {}))
        flat = ladders.get(dict(d.get("mode_cells", {})).get("flat_footed"))
        if flat is not None:               # package 81 B: the flat-footed and the touch have their own numbers
            self.modes.setToolTip(lt.titled(tr, ((tr("ladder.name.flat_footed"), flat[0]),
                                                 (tr("ladder.name.touch"), d["touch_parts"]))))
            for mode, parts in (("flat_footed", flat[0]), ("touch", d["touch_parts"])):
                title = tr("ladder.name." + mode)
                head = self.parts_of(self.mode_number(mode), modes.get(mode, ""), title)
                self.modes.cells[mode].setToolTip("\n".join(x for x in (head, lt.titled(tr, ((title, parts),))) if x))
        for cid, cell in self.cells.items():
            if cid == SB["ac_you"]:
                cell.caption.setText(tr("ac_cell." + cid))
                side = d.get("shield_side") or ""
                cell.value.setText(tr("ac.shield_side." + side) if side else "")
                cell.value.setWordWrap(True)       # package 67: words, not a number: they never widen the block
                cell.value.setObjectName("row_label")      # ... and words are not as large as a number
                cell.set_note("")
                continue
            primary, secondary, label, shield = info[cid]
            cell.caption.setText(tr(label) + (" " + tr("ac.shield_mark") if shield else ""))
            cell.value.setText(str(primary))
            names = pl.variant_labels(d, cid)    # package 35 (AC audit): the small number names its variant
            variants = pl.variant_list(d, cid)
            sec = names.get(dict(d.get("display", {})).get("secondary"), "")
            cell.set_note(tr("ac.variant_value", label=tr(sec), ac=secondary) if secondary != primary else "")
            # package 81 B: the variants only when they say more than the number, then the ranges of the enemy's roll
            said = "" if {ac for _, ac in variants} <= {primary} else ", ".join(
                tr("ac.variant_value", label=tr(lab), ac=ac) for lab, ac in variants)
            sides = dict(d.get("ladders", {}))
            made = self.parts_of("ac:" + cid, primary, tr(label))          # package 84: its parts too
            said = "\n".join(x for x in (made, said) if x)
            cell.set_situational(dict(getattr(self, "situational", {}) or {}).get("ac:" + cid, ()), tr, said,
                                 lt.side(tr, *sides[cid]) if cid in sides else "")
            _repolish(cell, "shield_cell" if shield else "cell")
