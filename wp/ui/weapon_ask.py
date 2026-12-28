"""The questions about a weapon (package 87D): it is not loaded; for which Str is the bow made."""
from PySide6.QtWidgets import QPushButton

from wp.app import weapon_words as ww
from wp.ui import components as cp

LOAD, ANYWAY = "load", "anyway"


def reload_button(tr, run, r):
    """In the row of an attack: loaded or not, and the press that loads."""
    b = cp.kind(QPushButton(tr("reload.button") if r["empty"] else tr("reload.loaded")), "segment")
    b.setEnabled(r["empty"])
    b.setToolTip(tr("reload.tip", n=r["reload"]))
    b.clicked.connect(lambda _=False, iid=r["weapon"]: run("reload_weapon", iid=iid))
    return b


def loaded(win, run, iids):
    """May the attack go on? An empty weapon is said and may be loaded at once; nothing is blocked."""
    ch = win.session.character
    if not ch.in_combat:
        return True
    empty = [i for i in iids if ww.is_empty(ch, i)]
    if not empty:
        return True
    names = ", ".join(ch.item(i).name for i in empty)
    got = win.ask_choice(win.tr("reload.ask", name=names), ((LOAD, win.tr("reload.button")), (ANYWAY, win.tr("reload.anyway"))), LOAD)
    if got == LOAD:
        for i in empty:
            if ww.is_empty(win.session.character, i):          # one press may have loaded both
                r = run("reload_weapon", iid=i)
                if not r.ok:
                    return False
    return bool(got)


def strength(win, params):
    """The parameters of taking a bow that is made for a Str; None = closed. Any other entry: unchanged."""
    entry = (params or {}).get("entry") or {}
    if win is None or not ww.asks_strength(entry):
        return params
    price, more = ww.prices(entry, bool(params.get("unchecked")))
    n = win.ask_int(entry.get("name", ""), win.tr("bow.ask", price=price, more=more), 0, lo=0)
    return None if n is None else dict(params, entry=ww.with_strength(entry, int(n)))
