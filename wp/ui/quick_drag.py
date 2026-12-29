"""The way into the quick panel (package 87B B-1.11 c): a right click on a thing of the sheet ("To the quick access": the first
empty cell, none = one more cell) and a drag of it onto a cell. source(win, widget, find): find(pos) -> the cells the thing
under the mouse can become. Putting something in is one step of the undo (Session.keep_layout)."""
import json

from PySide6.QtCore import QEvent, QMimeData, QObject, Qt
from PySide6.QtGui import QDrag
from PySide6.QtWidgets import QAbstractButton, QApplication

from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.ui import components as cp
from wp.ui import roll_copy as rc

MIME = "application/x-wipefinder-cell"
ITEMS = ("inventory", "pouch", "base", "gear")
TABS = {"feats": qc.ABILITY, "class": qc.ABILITY, "race": qc.ABILITY, "skills": qc.SKILL, "spells": qc.SPELL}


# ------------------------------------------------------------------ what a thing becomes
def cells(win, kind, oid):
    """The cells of one thing: an ability with several presses has one for each."""
    session = win.session
    if session.character is None or not oid:
        return []
    found = [(kind, oid)]
    if kind == qc.ABILITY:
        found = [(k, i) for k, i in qm.ability_cells(session, oid)]
    out = []
    for k, i in found:
        st = qc.state(session, win.tr, win.lang(), {"kind": k, "id": i, "name": ""})
        if st is not None and not st.gone:
            out.append({"kind": k, "id": i, "name": win_name(win, k, i, st)})
    return out


def win_name(win, kind, oid, st):
    if kind == qc.SKILL:
        from wp.ui import tab_logic as tl
        return tl.skill_name(win.tr, oid)
    return st.name


def page_cells(page, pos):
    """The row of a tab page under the mouse."""
    win, row = page.block.win, page.table.rowAt(pos.y())
    if win is None or not 0 <= row < len(page.rows) or not page.rows[row]:
        return []
    kind = qc.ITEM if page.TAB in ITEMS else TABS.get(page.TAB)
    key = page.rows[row]
    return [] if kind is None else cells(win, kind, key[-1] if page.TAB == "race" else key[0])


# ------------------------------------------------------------------ into the panel
def put(win, cell, i=None):
    """i = that cell; None = the first empty one, else one more. Returns the number of the cell or None."""
    session = win.session
    v = qc.view(session)
    n = v["cells"]
    if i is None:
        i = next((k for k, c in enumerate(v["layout"]) if not c), n)
    if i >= n and n >= qc.limits()[1]:
        rc.say(win, win.tr("quick.full"), cp.WARNING)
        return None
    fields = {qc.LAYOUT: qc.with_cell(session, i, cell)}
    if i >= n:
        fields = dict(fields, quick_cells=i + 1, quick_columns=v["columns"] if v["rows"] > 1 else i + 1)
    r = keep(win, fields)
    if r is None or not r.ok:
        return None
    rc.say(win, win.tr("quick.was_put", name=cell["name"], n=i + 1))
    return i


def keep(win, fields):
    """The change of the panel with its undo step."""
    session = win.session
    v = qc.view(session)
    was = {"quick_cells": v["cells"], "quick_columns": v["columns"], qc.LAYOUT: qc.full(session)}
    r = session.keep_layout(qc.CLASSIC, was, fields)
    if not r.ok:
        win.refusal(r)
    return r


def mime(cell):
    data = QMimeData()
    data.setData(MIME, json.dumps(cell).encode("ascii"))
    data.setText(cell["name"])
    return data


def read(data):
    """The cell of a drag, or None."""
    if not data.hasFormat(MIME):
        return None
    got = json.loads(bytes(data.data(MIME)).decode("ascii"))
    return got if isinstance(got, dict) and got.get("kind") and got.get("id") else None


# ------------------------------------------------------------------ the thing under the mouse
class Source(QObject):
    def __init__(self, widget, find):
        super().__init__(widget)
        self.widget, self.find, self.at = widget, find, None
        widget.installEventFilter(self)

    def start(self, cell):
        drag = QDrag(self.widget)
        drag.setMimeData(mime(cell))
        if isinstance(self.widget, QAbstractButton):
            self.widget.setDown(False)
        return drag.exec(Qt.CopyAction)

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QEvent.MouseButtonPress:
            self.at = event.position().toPoint() if event.button() == Qt.LeftButton else None
        elif kind == QEvent.MouseButtonRelease:
            self.at = None
        elif kind == QEvent.MouseMove and self.at is not None and event.buttons() & Qt.LeftButton:
            if (event.position().toPoint() - self.at).manhattanLength() >= QApplication.startDragDistance():
                found, self.at = self.find(self.at), None
                if found:
                    self.start(found[0])
                    return True
        return False


def source(win, widget, find, menu=True):
    """menu=False: the widget has a menu of its own that calls entries()."""
    old = getattr(widget, "quick_source", None)
    if old is None:
        widget.quick_source = Source(widget, find)
    else:
        old.find = find
    if menu and getattr(widget, "roll_menu", None) is None:
        rc.context(win, widget, ())


def entries(win, found):
    """((text, action), ...) for a small menu."""
    many = len(found) > 1
    return [(win.tr("quick.to_panel_one", name=c["name"]) if many else win.tr("quick.to_panel"), lambda c=c: put(win, c))
            for c in found]


def to_wheel(win, at, cell):
    """"Onto a wheel" (package 95 point 6): the wheels the player fills himself; a press puts the cell in or takes it out; a new wheel."""
    from wp.app import radial_data as rd
    from wp.ui import ns_card as nc
    s, tr = win.session, win.tr
    mine = [m for m in rd.menus(s) if m["source"] == rd.LIST]
    same = lambda c: (c["kind"], c["id"]) == (cell["kind"], cell["id"])       # noqa: E731

    def put_in(m):
        there = [c for c in m["items"] if same(c)]
        r = win.session_settings("menu_items", mid=m["id"], items=[c for c in m["items"] if not same(c)] + ([] if there else [cell]))
        if r.ok:
            rc.say(win, tr("wheel.taken" if there else "wheel.put", name=cell["name"], wheel=rd.menu_name(tr, m)))
        return r

    def new():
        name = win.ask_text(tr("wheel.new"), tr("wheel.new_name"), tr("wheel.first_name"))
        r = win.session_settings("menu_add", name=name) if (name or "").strip() else None
        return put_in(rd.menu(s, r.info["id"])) if r is not None and r.ok else r

    def fill(card):
        card.head(tr("wheel.to"))
        for m in mine:
            card.button(m["id"], rd.menu_name(tr, m), lambda m=m: put_in(m), checked=any(same(c) for c in m["items"]))
        card.button("new", tr("wheel.new"), new)
    return nc.show(win, fill, at)


def page_source(page):
    """A tab page whose rows can go into the panel (its table has a viewport of its own)."""
    if page.TAB in ITEMS or page.TAB in TABS:
        source(page.block.win, page.table.viewport(), lambda pos: page_cells(page, pos), menu=page.TAB != "spells")
