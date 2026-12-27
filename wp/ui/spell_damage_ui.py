"""The buttons "Damage 5d6" / "Healing 1d8+5" of a spell (package 91 point 1; wp/app/spell_throws.py): in the row of the
list, in the line of the last throw, in the small menu of a quick cell. A press only throws: it never costs mana or
actions. The first button = the ordinary throw; "v" beside it = the other cases ("the undead", "every round")."""
from PySide6.QtWidgets import QMenu, QPushButton

from wp.app import number_cards as nc
from wp.app import spell_throws as spt
from wp.app import strikes as st
from wp.rules_data import rules as rd
from wp.ui import components as cp
from wp.ui import hover_card as hc
from wp.ui import roll_copy as rc

MORE = "\u25be"


def throw(win, run, spid, case=0):
    return rc.throw_damage(win, run, st.spell_now(win.tr, win.session, spid, case))


def card(win, spid, case=0):
    """The small card of a throw of a spell: the hit when it has one, the damage or the healing."""
    moment = st.spell_now(win.tr, win.session, spid, case)
    if moment is None:
        return None
    row = moment.hits[0].row
    with rd.using(moment.then):
        return nc.whole(win.tr, win.session, row, hits=bool(row["hit"]), hurts=st.hurts(row), name=next(
            (x.name for x in moment.then.spells if x.spid == spid), row["name"]))


def _button(win, run, spid, case, words, tip, lit=False):
    b = QPushButton(words)
    b.setObjectName("small")
    if lit:
        cp.kind(b, "primary")
    b.setToolTip(win.tr("spell_damage.button_tip", text=tip))
    hc.attach(b, lambda: card(win, spid, case), sides=hc.UNDER)       # package 93 3.5
    b.clicked.connect(lambda _=False: throw(win, run, spid, case))
    return b


def row_buttons(win, run, spid, moment=None):
    """[the button of the ordinary throw, "v" of the others]; [] = the spell has no dice (its text says why it matters)."""
    found = spt.labels(win.tr, win.session, spid) if win is not None else ()
    if not found:
        return []
    lit = st.is_row(moment, "spell", spid)
    out = [_button(win, run, spid, *found[0], lit)]
    if len(found) > 1:
        more = cp.kind(QPushButton(MORE), "segment")
        more.setToolTip(win.tr("spell_damage.more_tip", n=len(found) - 1))
        more.clicked.connect(lambda _=False: open_menu(win, run, spid, more))
        out.append(more)
    return out


def open_menu(win, run, spid, at):
    """{number: action} of every throw of the spell."""
    menu, acts = QMenu(win), {}
    for case, words, tip in spt.labels(win.tr, win.session, spid):
        acts[case] = menu.addAction(words)
        acts[case].setToolTip(tip)
        acts[case].triggered.connect(lambda _=False, c=case: throw(win, run, spid, c))
    win.spell_damage_acts, win.spell_damage_menu = acts, menu
    if not win.quiet:
        menu.popup(at.mapToGlobal(at.rect().bottomLeft()))
    return acts


def others(win, run, moment):
    """The other throws of the spell of the last cast, for the line under it: {"case:1": button}."""
    if moment.kind != "spell":
        return {}
    return {"case:%d" % case: _button(win, run, moment.oid, case, words, tip)
            for case, words, tip in spt.labels(win.tr, win.session, moment.oid)[1:]}


def extras(win, run, spid):
    """The entries of the small menu of a cell: (key, words, what a press does, may it)."""
    return [("hurt:%d" % case, words, lambda c=case: throw(win, run, spid, c), True)
            for case, words, _tip in spt.labels(win.tr, win.session, spid)]
