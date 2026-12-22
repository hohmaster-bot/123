"""Copying a roll (package 79b part E): the text of wp/app/roll_text.py to the clipboard and a short message. In combat
copying an attack IS the attack (one press: the text with the numbers of now, then use_attack, never counted twice); out
of combat it only copies. A refused attack copies nothing. The program rolls no dice."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QMenu, QPushButton

from wp.app import attack_rows as ar
from wp.app import quick_more as qm
from wp.app import roll_text as rt
from wp.ui import components as cp

MARK = "\u29c9"                            # the small "copy" sign of a row


def clipboard(win):
    """win.clipboard (the tests put their own there), else the one of the system."""
    return getattr(win, "clipboard", None) or QGuiApplication.clipboard()


def say(win, text):
    from wp.ui import lite_mode
    from wp.ui.radial_window import WinHost
    mode = lite_mode.of(win)
    if mode is not None and mode.on:
        mode.lite.say(text)
    else:
        WinHost(win).say(text)


def put(win, text, what):
    clipboard(win).setText(text)
    say(win, win.tr("roll.copied", what=what))


def fmt(session):
    return session.setting("roll_format")


def parts(session):
    return tuple(p for p in rt.PARTS if session.setting("roll_" + p))


def short(name, total):
    """"Athletics 1d20+7" of the message."""
    return "%s %s%s" % (name, rt.die(), "%+d" % total if total else "")


def attack_of(tr, session, rid):
    """The rows of one press: the attack, and the off hand of two weapons; their names in words."""
    rows = ar.rows(session)
    for i, r in enumerate(rows):
        if r["kind"] == "attack" and r["id"] == rid:
            off = [x for x in rows[i + 1:][:1] if x["kind"] == "off"]
            return [dict(x, name=qm.attack_name(tr, x)) for x in [r] + off]
    return []


def copy_attack(win, run, rid):
    """run(command, **params) = the run of the page the press came from."""
    tr, session = win.tr, win.session
    rows = attack_of(tr, session, rid)
    if not rows:
        return None
    chosen = parts(session)
    text = rt.attack(tr, rows, fmt(session), chosen)       # the text BEFORE the count goes on
    what = ", ".join(short(r["name"], r["to_hit"]) for r in rows)
    result = None
    if session.view("combat")["in_combat"] or not rows[0]["available"]:
        result = run("use_attack", rid=rid)
        if not result.ok:
            return result
    if text:
        put(win, text, what)
    else:
        say(win, tr("roll.nothing"))
    return result


def press_attack(win, run, rid):
    """The attack button (the setting "the attack button copies the roll")."""
    if not win.session.setting("roll_button_copies"):
        return run("use_attack", rid=rid)
    return copy_attack(win, run, rid)


def maneuver_of(session, mid):
    return next((r for r in ar.rows(session) if r["kind"] == "maneuver" and r["id"] == mid), None)


def copy_maneuver(win, mid, cmb=False):
    tr, session = win.tr, win.session
    row = maneuver_of(session, mid)
    if row is None or not row["rows"]:
        return None
    _name, to_hit, _damage, check = row["weapons"][0]     # the message names the first weapon
    if cmb:
        text = rt.combat_maneuver(tr, row["name"], [(n or tr("attack.unarmed"), c) for n, _h, _d, c in row["weapons"]])
        total = check
    else:
        rows = [dict(r, name=qm.attack_name(tr, r)) for r in row["rows"]]
        text = rt.maneuver(tr, row["name"], rows, fmt(session), parts(session))
        total = to_hit
    put(win, text, short(row["name"], total))
    return text


def copy_check(win, number, name):
    """A skill or a save."""
    tr, session = win.tr, win.session
    put(win, rt.check(tr, session, number, name, fmt(session)), short(name, int(session.view("sources", number=number)["total"])))


def context(win, widget, entries):
    """The right mouse button: entries = ((text key, action), ...); widget.roll_menu() makes the menu (the tests too)."""
    def make():
        menu = QMenu(widget)
        widget.roll_actions = {key: menu.addAction(win.tr(key)) for key, _do in entries}
        for key, do in entries:
            widget.roll_actions[key].triggered.connect(lambda _=False, run=do: run())
        widget.menu_shown = menu
        return menu

    def show(pos):
        menu = make()
        if not win.quiet:
            menu.popup(widget.mapToGlobal(pos))
    widget.roll_menu = make
    widget.setContextMenuPolicy(Qt.CustomContextMenu)
    widget.customContextMenuRequested.connect(show)


def button(win, do, parent=None):
    """The small copy sign of a row."""
    b = cp.kind(QPushButton(MARK, parent), "segment")
    b.setToolTip(win.tr("roll.copy_mark"))
    b.clicked.connect(lambda _=False: do())
    return b
