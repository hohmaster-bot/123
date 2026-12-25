"""Package 68: the resources outside the resources block.

PoolRows: the lines of the Class tab ("class_tab" place, RULES/resources.md "Resources from sources"): the name, the
number, -1 / +1 (adjust_value, as everywhere) and the buttons of its actions; nothing to show = no widget.
feat_actions / actions_menu: the resource actions of one ability (the button of the Feats tab: the staff reservoir is
reachable from its source too). Every change is a command; no number is computed here.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMenu, QVBoxLayout, QWidget

from wp.app import number_tips as nt
from wp.app import pool_texts as pt
from wp.i18n import numbers as num
from wp.ui import account_block as ab

POOL = "pool:"


def feat_actions(view, fid):
    """((pool id, action, back), ...) of the resources the ability `fid` gives; view = the resources view."""
    return tuple((pid, act, back) for pid, _name, _row in view["pools"] if view["pool_info"][pid]["feat"] == fid
                 for act, back in ab.directions(view["pool_info"][pid]["actions"]))


def actions_menu(page, fid):
    """The menu of the ability's resource actions (None = it has none)."""
    tr, found = page._tr, feat_actions(page.session.view("resources"), fid)
    if not found:
        return None
    menu = QMenu(page)
    menu.setAttribute(Qt.WA_DeleteOnClose)
    for pid, act, back in found:
        a = menu.addAction(pt.action_line(tr, act, back))
        a.triggered.connect(lambda _=False, p=pid, x=act, b=back: ab.press_action(page, p, x, b))
    return menu


class PoolRows(QWidget):
    def __init__(self, page, where=pt.CLASS_TAB):
        super().__init__()
        self.page, self.where, self.rows = page, where, {}
        self.list = QVBoxLayout(self)
        self.list.setContentsMargins(0, 0, 0, 0)

    def show_rows(self, tr, session):
        view = session.view("resources")
        ab.clear(self.list)
        self.rows = {}
        for pid, name, row in view["pools"]:
            if view["pool_info"][pid]["where"] == self.where:
                self.list.addWidget(self._row(tr, session, pid, name, row, view["pool_info"][pid]))
        self.setVisible(bool(self.rows))

    def _row(self, tr, session, pid, name, row, info):
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        value = num.of(row["current"], row["max"]) if not info["counter"] else str(row["current"])
        text = QLabel(tr("account.pool", name=name, value=value))
        text.setWordWrap(True)
        text.setToolTip(nt.tip(tr, session, POOL + pid, value, pt.hover_lines(tr, info), name=name))
        lay.addWidget(text, 1)
        parts = {"text": text}
        for key, delta in (("minus", -1), ("plus", 1)):
            parts[key] = ab.small_button(w, tr("resources.button." + key),
                                         lambda d=delta: self.page.run("adjust_value", resource=POOL + pid, delta=d))
            lay.addWidget(parts[key])
        for i, (act, back) in enumerate(ab.directions(info["actions"])):
            b = ab.small_button(w, pt.label(tr, act, back), lambda a=act, k=back: ab.press_action(self.page, pid, a, k))
            b.setToolTip(pt.action_line(tr, act, back))
            parts["action:%d" % i] = b
            lay.addWidget(b)
        w.setEnabled(not info["idle"])                     # package 87C: a counter of a combat
        self.rows[pid] = parts
        return w
