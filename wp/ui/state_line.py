"""The state of the character (package 70, stage 4): OT, pain, morale and the weight in one line under the name (the header)
or, when the header has no room for it, in the bottom strip (wp/ui/bottom_strip.py): the same texts and the same clicks.
Package 84: in combat the numbers are large and the round stands with them; on Lite the same parts are a row of the
combat page (ScoreLine).

texts(tr, session) -> {id: (text, object name of the label)}; press(win, nid): OT -> the Injuries window (part D), the
morale in combat -> the typed number (set_morale), every other number -> its sources; the right button = the sources. The morale is the FINAL one: the
typed scale and the effects on it. Reads only views (D25)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import number_tips as nt
from wp.ui import components as cp
from wp.ui import params_logic as pl
from wp.ui import score_cell as sc
from wp.ui.flow_layout import FlowLayout
from wp.ui.number_click import open_number
from wp.ui.sources_dialog import open_sources

CELLS = ("ot", "pain", "morale", "load")
PAIN, MORALE, LOAD = "pain", "morale", "load"
ROUND = sc.ROUND
LITE_CELLS = ("round", "pain", "morale", "ot")
GAP = 8                                # px between the parts of the line
READS = ("resources", "combat", "sheet", "items")


def ask_morale(win, run):
    """The typed morale scale (command set_morale); None when the question is closed."""
    m = win.session.view("combat")["morale"]
    n = win.ask_int(win.tr("pressure.title"), win.tr("pressure.ask", lo=m["min"], hi=m["max"]), m["stored"], lo=m["min"])
    return None if n is None else run("set_morale", value=n)


def press(win, nid, button=Qt.LeftButton):
    if win is None or win.session.character is None:
        return None
    if button == Qt.RightButton:
        return open_sources(win, nid)
    if button != Qt.LeftButton:
        return None
    if nid != MORALE or not win.session.view("combat")["in_combat"]:
        return open_number(win, nid)

    def run(command, **params):
        r = win.session.dispatch(command, **params)
        if not r.ok:
            win.refusal(r)
        return r
    return ask_morale(win, run)


def load_of(session):
    """(carried, the maximum, the category, the light limit) of the items view."""
    ld = session.view("items")["load"]
    return ld["carried_l"], ld["heavy_max_l"], pl.load_category(ld["carried_l"], ld["light_max_l"], ld["heavy_max_l"]), \
        ld["light_max_l"]


def texts(tr, session):
    res = session.view("resources")
    have, most, cat, _light = load_of(session)
    over = cat == pl.OVER
    weight = tr("state.load_of", have=have, max=most) + (": " + tr("state.overload") if over else "")
    return {"ot": (str(int(res["ot"])), ""), PAIN: (str(int(res["pain"])), ""),
            MORALE: (pl.signed(session.view("combat")["morale"]["bonus"]), ""),     # package 85: what the rolls get
            LOAD: (weight, "overload" if over else "")}


def tip(tr, session, nid, text):
    extra, click = (), None
    if nid == PAIN:                                    # package 84: what the number does now
        extra = (tr("state.pain_tip", n=session.view("resources")["pain_penalty"]),)
    if nid == LOAD:
        have, _most, cat, _light = load_of(session)
        extra = (tr("load." + cat),)
    if nid == MORALE:
        m = session.view("combat")["morale"]           # Q473: the hover names the bonus that the scale gives to the rolls
        if m["active"]:
            extra = (tr("pressure.tip.bonus", bonus="%+d" % m["bonus"], scale="%+d" % m["scale"], d=m["divisor"]),)
            click = tr("state.morale_click")
        else:
            extra = (tr("pressure.tip.bonus", bonus="%+d" % m["bonus"], scale="%+d" % m["scale"], d=m["divisor"]),
                     tr("state.morale_out"))
    return nt.tip(tr, session, nid, text, extra, click=click)


def caption(tr, nid):
    """The pain keeps its sign: its colour is close to the class pools for a colour-blind eye (package 67)."""
    return (cp.mark(nid) + " " if nid == PAIN else "") + tr("state." + nid)


def put(tr, session, cell, texts_now, large, in_combat):
    """One part filled: the word, the number, its colour, the hover; the round only in combat."""
    nid = cell.nid
    if nid == ROUND:
        cell.setVisible(in_combat)
        if in_combat:
            cell.put(tr("state.round"), str(session.view("combat")["round"]), large)
            cell.setToolTip(tr("combat.round", n=session.view("combat")["round"]))
        return
    text, name = texts_now[nid]
    cell.put(caption(tr, nid), text, large, plain=name)
    cell.number.setMinimumHeight(cell.number.fontMetrics().height())    # package 77: a large scale cut the line
    cell.setToolTip(tip(tr, session, nid, text))


class StateLine(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.reads, self.cells = block, READS, {}
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(GAP)
        for nid in (ROUND,) + CELLS:
            self.cells[nid] = sc.ScoreCell(nid, self.open)
            lay.addWidget(self.cells[nid])
        lay.addStretch(1)

    def box_cells(self):
        """Package 86 L1 (the header): each number in its own small box, the word above it."""
        for cell in self.cells.values():
            cell.boxed()

    def open(self, nid, button=Qt.LeftButton):
        return None if nid == ROUND else press(self.block.win, nid, button)

    def show_data(self, tr, session):
        now, fighting = texts(tr, session), bool(session.view("combat")["in_combat"])
        for cell in self.cells.values():
            put(tr, session, cell, now, fighting, fighting)
        self.updateGeometry()


class ScoreLine(StateLine):
    """Lite, the top of the combat page: round, pain, morale, OT (package 84; no weight there)."""

    def __init__(self, block):
        QWidget.__init__(self)
        self.block, self.reads, self.cells = block, READS, {}
        lay = FlowLayout(self, spacing=GAP)
        for nid in LITE_CELLS:
            self.cells[nid] = sc.ScoreCell(nid, self.open)
            lay.addWidget(self.cells[nid])
