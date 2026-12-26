"""A resource the fight itself changes ("Pace 3 / 6", package 88 B1) beside the movements, in the window and in Lite: one button, its
menu = more, less, the actions of the resource and what changes it by itself. Under it a row of what is paid from it (B2)."""
from PySide6.QtWidgets import QPushButton

from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import throw_rows as tw
from wp.ui import account_block as ab
from wp.ui import components as cp
from wp.ui import run_action as act


def _keys(rows):
    return [(fid, aid, name) for fid, aid, name, _text, _can in rows]


def show(tab, tr, fight):
    rows = qm.gauges(tab.session)
    tab.gauge.setVisible(bool(rows))
    tab.gauge.setText("; ".join("%s: %d%s" % (name, have, " / %d" % most if most else "") for _pid, name, have, most, _auto in rows))
    tab.gauge.setToolTip(tr("gauge.tip"))
    wanted = tuple(x for r in rows if fight for x in qm.spenders(tab.session, r[0]))
    if _keys(wanted) != _keys(tab.spender_rows):
        for b in tab.spenders.values():
            cp.drop_focus(b)
            tab.spend_row.removeWidget(b)
            b.deleteLater()
        tab.spenders = {}
        for fid, aid, name, _text, _can in wanted:
            b = tab.spenders[aid] = QPushButton(name)
            b.clicked.connect(lambda _=False, f=fid, a=aid, n=name: press_ability(tab, f, a, n))
            tab.spend_row.addWidget(b)
    tab.spender_rows = wanted
    for _fid, aid, _name, text, can in wanted:
        tab.spenders[aid].setEnabled(can)
        tab.spenders[aid].setToolTip(text)


def press_ability(tab, fid, aid, name):
    f, a = tw.active(tab.session, fid, aid)
    r, text = act.use_active(tab.win, tab.run, fid, aid, qc.active_hover(tab.session, f, a), name)
    if text and tab.win is not None:
        tab.win.status(text)
    return r


def press(tab, pid, what):
    if what in (qm.PLUS, qm.MINUS):
        return tab.run("adjust_value", resource="pool:" + pid, delta=1 if what == qm.PLUS else -1)
    return tab.run("pool_action", pid=pid, action=what)


def menu(tab):
    """{"<resource>:<press>" or "<resource>:rule:<cause>": action}."""
    tr, acts, rows = tab._tr, {}, qm.gauges(tab.session)
    if not rows:
        return acts
    out = tab._menu()
    for pid, _name, _have, _most, auto in rows:
        p = next(p for p in tab.session.character.pools if p.pid == pid)
        for what in qm.presses_of(p):
            a = acts["%s:%s" % (pid, what)] = out.addAction(qm.pool_words(tr, p, what))
            a.triggered.connect(lambda _=False, i=pid, w=what: press(tab, i, w))
        out.addSeparator()
        acts.update({"%s:rule:%s" % (pid, c): a for c, a in ab.rule_actions(out, tab, tr, pid, auto).items()})
        out.addSeparator()
    tab._popup(out, tab.gauge)
    return acts
