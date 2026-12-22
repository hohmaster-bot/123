"""The state of the character (package 70, stage 4): OT, pain, morale and the weight in one line under the name (the header)
or, when the header has no room for it, in the bottom strip (wp/ui/bottom_strip.py): the same texts and the same clicks.

texts(tr, session) -> {id: (text, object name of the label)}; press(win, nid): OT -> the Injuries window (part D), the
morale in combat -> the typed number (set_morale), every other number -> its sources; the right button = the sources. The morale is the FINAL one: the
typed scale and the effects on it. Reads only views (D25)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from wp.app import number_tips as nt
from wp.theme import qss
from wp.ui import components as cp
from wp.ui import params_logic as pl
from wp.ui.number_click import open_number
from wp.ui.sources_dialog import open_sources

CELLS = ("ot", "pain", "morale", "load")
PAIN, MORALE, LOAD = "pain", "morale", "load"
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
            MORALE: (pl.signed(session.view("sources", number=MORALE)["total"]), ""), LOAD: (weight, "overload" if over else "")}


def tip(tr, session, nid, text):
    extra, click = (), None
    if nid == LOAD:
        have, _most, cat, _light = load_of(session)
        extra = (tr("load." + cat),)
    if nid == MORALE:
        m = session.view("combat")["morale"]           # Q473: the hover names the bonus that the scale gives to the rolls
        if m["active"]:
            extra = (tr("pressure.tip.bonus", bonus="%+d" % m["bonus"], scale="%+d" % m["scale"], d=m["divisor"]),)
            click = tr("state.morale_click")
        else:
            extra = (tr("state.morale_out"),)
    return nt.tip(tr, session, nid, text, extra, click=click)


def caption(tr, nid):
    """The pain keeps its sign: its colour is close to the class pools for a colour-blind eye (package 67)."""
    return (cp.mark(nid) + " " if nid == PAIN else "") + tr("state." + nid)


class StateText(QLabel):
    """One part of the line, "OT 3": never smaller than the least click area."""
    LEAST = int(qss.load_shell()["min_target"])

    def __init__(self, nid, on_click):
        super().__init__()
        self.nid, self.on_click = nid, on_click
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumSize(self.LEAST, self.LEAST)

    def mouseReleaseEvent(self, event):
        self.on_click(self.nid, event.button())
        super().mouseReleaseEvent(event)


class StateLine(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.reads, self.cells = block, READS, {}
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(GAP)
        for nid in CELLS:
            self.cells[nid] = StateText(nid, self.open)
            lay.addWidget(self.cells[nid])
        lay.addStretch(1)

    def open(self, nid, button=Qt.LeftButton):
        return press(self.block.win, nid, button)

    def show_data(self, tr, session):
        for nid, (text, name) in texts(tr, session).items():
            c = self.cells[nid]
            c.setText("%s %s" % (caption(tr, nid), text))
            if c.objectName() != name:
                c.setObjectName(name)
                cp.repolish(c)
            c.setMinimumHeight(max(c.LEAST, c.fontMetrics().height()))       # package 77: a large scale cut the line
            c.setToolTip(tip(tr, session, nid, text))
