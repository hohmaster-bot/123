"""The line under the last attack (package 87A M6; wp/app/strikes.py): the switches of the damage and "which
strikes hit"; with a title and a damage button of its own where its row is not in the list. One line, never a question.
fill(...) -> its widgets by a key: title, damage, sid:<status id>, hit:<n>."""
from PySide6.QtWidgets import QLabel, QPushButton

from wp.app import number_cards as nc
from wp.app import strikes as st
from wp.ui import components as cp
from wp.ui import hover_card as hc
from wp.ui import roll_copy as rc
from wp.ui import spell_damage_ui as spd


def damage_button(win, run, text, press, lit=False):
    b = QPushButton(text)
    b.setObjectName("small")
    if lit:
        cp.kind(b, "primary")
    b.setToolTip(win.tr("strike.damage_tip" if lit else "strike.damage_row_tip"))
    b.clicked.connect(lambda _=False: press())
    return b


def switch(run, sid, on):
    """The tick of a switch of the damage = the status itself: one state, seen in both places."""
    return run("activate_status" if on else "remove_status", sid=sid)


def _tick(text, on, tip, press, enabled=True):
    b = cp.kind(QPushButton(text), "segment")
    b.setCheckable(True)
    b.setChecked(bool(on))
    b.setEnabled(enabled)
    b.setToolTip(tip)
    b.clicked.connect(lambda state: press(bool(state)))
    return b


def _mark(win, session, moment, **what):
    st.tick(session, moment, **what)
    win.character_changed()


def fill(line, tr, win, session, run, moment, titled):
    out = {}
    if titled:
        out["title"] = QLabel(tr("strike.title_spell" if moment.kind == "spell" else "strike.title", name=moment.name))
        text = st.named(tr, moment, st.button_text(tr, session, moment))
        out["damage"] = damage_button(win, run, text, lambda: rc.throw_damage(win, run, moment), True)
        hc.attach(out["damage"], nc.of_moment(tr, session, moment), sides=hc.UNDER)
        out.update(spd.others(win, run, moment))
    now = st.state(session, moment)
    for t in st.ticks(tr, session, moment):
        tip = "\n".join(x for x in (t["name"], t["why"], t["tip"]) if x)
        out["sid:" + t["sid"]] = _tick(t["label"], t["on"], tip, lambda on, s=t["sid"]: switch(run, s, on),
                                       t["on"] or not t["why"])
    for a in st.after_buttons(session, moment):          # package 87D N9
        b = cp.kind(QPushButton(a["name"]), "segment")
        b.setEnabled(not a["done"])
        b.setToolTip(tr("after.done") if a["done"] else tr("after.tip"))
        b.clicked.connect(lambda _=False, x=a: rc.after_press(win, run, moment, x))
        out["after:" + a["aid"]] = b
    if len(moment.hits) > 1:
        out["hits"] = QLabel(tr("strike.hits"))
        out["hits"].setToolTip(tr("strike.hits_tip"))
        for n in range(len(moment.hits)):
            def press(on, i=n):
                missed = set(st.state(session, moment)["missed"])
                _mark(win, session, moment, missed=tuple(sorted(missed - {i} if on else missed | {i})))
            out["hit:%d" % n] = _tick(str(n + 1), n not in now["missed"], tr("strike.hits_tip"), press)
    for w in out.values():
        line.addWidget(w)
    line.addStretch(1)
    return out
