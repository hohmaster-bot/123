"""The bottom strip of the main window (package 35; package 70, stage 4: UI/DESIGN_DECISIONS_2026-12-15.md): OT, pain,
morale and the weight with the whole phrase of its category, ONLY when the header has no room for its state line (never
both), and the player's own second strip (the menu "View": data "second_strip", the profile field "strips").

Every cell is one line: the caption, the value, the note; the clicks are those of the state line (wp/ui/state_line.py), any
other number opens its sources. A cell is as wide as its text, so the long overload phrase is whole at 1366 px.
Reads only views (strip_logic); never changes the character itself (D25)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel

from wp.app import number_tips as nt
from wp.ui import components as cp
from wp.ui import score_cell as sc
from wp.ui import state_line as st
from wp.ui import strip_logic as sl
from wp.ui.blocks import Block
from wp.ui.flow_layout import FlowLayout
from wp.ui.number_click import open_number
from wp.ui.screen_blocks import SB

CLASSIC = "classic"
CELL_GAP, SIDE = 6, 4                  # px between the parts of a cell, inside its border


class StripCell(QFrame):
    def __init__(self, nid, on_click):
        super().__init__()
        self.nid, self.on_click = nid, on_click
        self.setObjectName("cell")
        self.setCursor(Qt.PointingHandCursor)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(SIDE, 0, SIDE, 0)
        lay.setSpacing(CELL_GAP)
        self.caption, self.value, self.note = QLabel(), QLabel(), QLabel()
        self.caption.setObjectName("muted")
        self.value.setObjectName("row_label")
        self.note.setObjectName("muted")
        for w in (self.caption, self.value, self.note):
            lay.addWidget(w)
        self.setMinimumHeight(sc.ScoreCell.LEAST)

    def mouseReleaseEvent(self, event):
        self.on_click(self.nid, event.button())
        super().mouseReleaseEvent(event)


def toggle_second(win):
    """The player's own second strip on / off (a settings command, the menu "View")."""
    prof = win.session.profile(CLASSIC)
    strips = [] if prof.get("strips") else [list(SB["second_strip"])]
    return win.session_settings("profile_set", mode=CLASSIC, pid=prof.get("id"), strips=strips)


class BottomStrip(Block):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.title.hide()
        self.flow = FlowLayout(spacing=CELL_GAP)
        self.box.addLayout(self.flow, 1)
        self.reads = tuple(self.reads) + ("resources", "combat", "sheet", "items")
        self.cells, self.layout_rows, self.session, self._tr, self.data, self.main = {}, [], None, None, None, False

    def rows(self):
        rows = sl.strips(self.session.profile(CLASSIC), SB) if self.session is not None else []
        return rows if self.main else rows[1:]

    def here(self):
        return bool(self.rows())

    def set_main(self, on):
        """The header has no room for the state line: its numbers stand here."""
        if on != self.main:
            self.main = on
            self._show()

    def _build(self, rows):
        if rows == self.layout_rows:
            return
        st_old = list(self.cells.values())
        while self.flow.count():
            self.flow.takeAt(0)
        for w in st_old:
            w.hide()
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.cells = {}
        for r, row in enumerate(rows):
            if self.main and r == 0 and any(nid in st.CELLS for nid in row):
                row = (st.ROUND,) + tuple(row)
            for nid in row:
                c = self.cells[(r, nid)] = StripCell(nid, self.open_cell)
                self.flow.addWidget(c)
        self.layout_rows = [list(r) for r in rows]

    def open_cell(self, nid, button=Qt.LeftButton):
        if self.win is None or self.session is None or self.session.character is None:
            return None
        if nid in st.CELLS:
            return st.press(self.win, nid, button)
        return open_number(self.win, nid) if button == Qt.LeftButton else None

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        if session.character is not None:
            self.data = {v: session.view(v) for v in ("resources", "combat", "sheet", "items")}
        self._show()

    def apply_look(self, colors, scale, session):
        self.session = session
        self._show()

    def _show(self):
        if self._tr is None or self.session is None:
            return
        tr = self._tr
        self._build(self.rows())
        self.stale = True
        if self.data is None:
            return
        fighting = bool(self.data["combat"]["in_combat"])
        for (_r, nid), c in self.cells.items():
            if nid == st.ROUND:                 # package 84: the round stands with the large numbers of a fight
                c.setVisible(fighting)
                c.caption.setText(tr("state.round"))
                c.value.setText(str(self.data["combat"]["round"]) if fighting else "")
                c.value.setObjectName(sc.number_name(nid, "0", True))
                cp.repolish(c.value)
                c.note.hide()
                continue
            state = nid in st.CELLS
            c.caption.setText(st.caption(tr, nid) if state else tr("number." + nid))
            text, note, style = self._cell(tr, nid)
            c.setVisible(bool(text))       # a fast healing 0 is not shown (package 55)
            c.value.setText(text)
            c.note.setText(note)
            c.note.setVisible(bool(note))
            big = state and (fighting or sc.tone(nid, text))      # a calm number stays as the strip writes it
            name = style or (sc.number_name(nid, text, fighting) if big else "row_label")
            if c.value.objectName() != name:
                c.value.setObjectName(name)
                cp.repolish(c.value)
            moves = nt.move_lines(tr, self.data["sheet"]) if nid == "speed" else ()
            c.setToolTip(st.tip(tr, self.session, nid, text) if state else nt.tip(tr, self.session, nid, text, moves))

    def _cell(self, tr, nid):
        """(value, note, object name): the weight with its whole phrase and both limits."""
        if nid == st.MORALE:
            return st.texts(tr, self.session)[nid][0], "", ""
        d = self.data
        got = sl.cell(nid, d["resources"], d["combat"], d["sheet"], d["items"])
        if got is None:
            return "", "", ""
        if got == sl.OTHER:                # any other sheet number: its sources total
            return str(self.session.view("sources", number=nid)["total"]), "", ""
        value, note, style = got
        if isinstance(value, tuple):
            value = tr(value[0], values=value[1])
        if isinstance(note, tuple):
            key, values, cat = note
            note = "%s; %s" % (tr(cat), tr(key, values=values))
        return value, note, style
