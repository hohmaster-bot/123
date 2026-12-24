"""Copying a roll (package 79b part E): the text of wp/app/roll_text.py to the clipboard and a short message. In combat
copying an attack IS the attack (one press: the text with the numbers of now, then use_attack, never counted twice); out
of combat it only copies. A refused attack copies nothing. The program rolls no dice."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QMenu, QPushButton

from wp.app import attack_rows as ar
from wp.app import press_data as pd
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import roll_text as rt
from wp.app import special_rows as sr
from wp.app import standard_rows as sdr
from wp.ui import components as cp
from wp.ui import roll20_ui

SAVES = ("fort", "ref", "will")          # the numbers that are a roll of the player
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
    """THE place of every copied roll; package 86 R: when the player chose it, the same text goes into Roll20."""
    clipboard(win).setText(text)
    say(win, win.tr("roll.copied", what=what))
    roll20_ui.throw(win, text, what)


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


def _aimed(tr, win, rows):
    """Package 83 E1: -N to hit and +N to the lucky attack (its number gets lower by N)."""
    n = pd.aimed_number(win.session.character)
    return [dict(r, to_hit=r["to_hit"] - n, lucky=r["lucky"] - n, name="%s, %s" % (r["name"], tr("way.aimed")),
                 hit_lines=tuple(r["hit_lines"]) + (("way_aimed", -n, ()),)) for r in rows]


def copy_attack(win, run, rid, way=""):
    """run(command, **params) = the run of the page the press came from; way (package 83 E): aimed / aggressive."""
    tr, session = win.tr, win.session
    rows = attack_of(tr, session, rid)
    if not rows:
        return None
    chosen = parts(session)
    if way == pd.AIMED:
        rows = _aimed(tr, win, rows)
        chosen = chosen if not chosen or "lucky" in chosen else chosen + ("lucky",)
    text = rt.attack(tr, rows, fmt(session), chosen)       # the text BEFORE the count goes on
    if way == pd.AGGRESSIVE and text:
        text += rt.NL + "%s: %s" % (rt.clean(tr("way.aggressive")), rt.clean(tr("way.aggressive.text")))
    what = ", ".join(short(r["name"], r["to_hit"]) for r in rows)
    result = None
    if session.view("combat")["in_combat"] or not rows[0]["available"]:
        result = run("use_attack", rid=rid, **({"way": way, "label": tr("way.aggressive")} if way else {}))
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


def free_choices(tr, session):
    """((record id, name, may be made, why not in words), ...): every attack possible now, for the reaction's menu."""
    out = []
    for r in ar.rows(session):
        if r["kind"] == "attack" and r["available"]:
            why = tr("attack.free_unqualified") if r["unqualified"] else ""
            out.append((r["id"], qm.attack_name(tr, r), not why, why))
    return tuple(out)


def free_attack(win, run, rid):
    """A free attack: one reaction, the roll without the iterative penalty, the series does not count it."""
    tr, session = win.tr, win.session
    row = ar.free_row(session, rid)
    if row is None:
        return None
    named = dict(row, name=qm.attack_name(tr, dict(row, way=way_of(session, row))))
    text = rt.attack(tr, [named], fmt(session), parts(session))
    result = run("free_attack", rid=rid)
    if result.ok and text:
        put(win, text, short(named["name"], named["to_hit"]))
    return result


def way_of(session, row):
    from wp.app import mastery_data
    return mastery_data.group_name(session, row["way"]) if row.get("way") else ""


def attack_ways(win, run, rid):
    """The two ways of pressing an attack of a weapon (package 83 E1) as menu entries: (text key, action)."""
    return (("way.aimed", lambda: copy_attack(win, run, rid, pd.AIMED)),
            ("way.aggressive", lambda: copy_attack(win, run, rid, pd.AGGRESSIVE)))


def copy_standard(win, mid, record="", run=None):
    """A press of a maneuver everybody has (package 83 E): the number without a weapon or with the armed thing."""
    tr, session = win.tr, win.session
    row = sdr.row(session, tr, mid)
    if row is None:
        return None
    text, total = sdr.text(tr, row, record)
    if session.view("combat")["in_combat"]:
        result = (run or _run(win))("use_standard", mid=mid, record=record)
        if not result.ok:
            return None
    put(win, text, short(row["name"], total))
    return text


def maneuver_of(session, mid):
    return next((r for r in ar.rows(session) if r["kind"] == "maneuver" and r["id"] == mid), None)


def copy_maneuver(win, mid, cmb=False, run=None, record=""):
    """A press of a special attack or a maneuver (packages 80, 83 C): the text of now, then the command pays the price
    and, in combat, spends the actions and moves the iteration. record = the attack of the weapon pressed. A press that
    is refused copies nothing; out of combat a free one only copies."""
    tr, session = win.tr, win.session
    row = maneuver_of(session, mid)
    if row is None:
        return None
    if not row["rows"]:
        (run or _run(win))("use_maneuver", mid=mid)       # it says why
        return None
    i = row["records"].index(record) if record in row["records"] else next(
        (n for n, need in enumerate(row["needs"]) if not need), 0)        # the first weapon it works with
    _name, to_hit, _damage, check = row["weapons"][i]     # the message names that weapon
    if cmb:
        text = rt.combat_maneuver(tr, row["name"], [(n or tr("attack.unarmed"), c) for n, _h, _d, c in row["weapons"]])
        total = check
    else:
        entries = [dict(r, name=qm.attack_name(tr, r)) for r in row["rows"]]
        named = dict(row, rows=entries, weapon_names=tuple(r["name"] for r in entries))
        text = rt.special(tr, named, i, fmt(session), parts(session))
        total = check if row["roll"] == "cmb" else to_hit
    combat = session.view("combat")["in_combat"]
    if sr.pays(row) or not row["available"] or combat and (row["counts"] or row["actions"]):
        result = (run or _run(win))("use_maneuver", mid=mid, record=row["records"][i])
        if not result.ok:
            return None
    if text:
        put(win, text, short(row["name"], total) if row["roll"] != "none" else row["name"])
    else:
        say(win, tr("roll.nothing"))
    return text


def _run(win):
    """The run of the combat block (journal line, the refusal said, the window refreshed)."""
    combat = win.blocks.get("combat")
    if combat is not None:
        return combat.run

    def run(command, **params):
        r = win.session.dispatch(command, **params)
        win.character_changed()
        return r
    return run


def copy_check(win, number, name):
    """A skill or a save."""
    tr, session = win.tr, win.session
    put(win, rt.check(tr, session, number, name, fmt(session)), short(name, int(session.view("sources", number=number)["total"])))


def cell_extras(win, run, cell):
    """The other ways of a quick cell, for its small menu: ((key, text, action, may be done), ...). An attack: its copy
    and the free attack; a maneuver: its copy and the roll of the combat maneuver; a skill or a save: its copy."""
    tr, session = win.tr, win.session
    kind, oid = cell["kind"], cell["id"]
    out = []
    if kind == qc.ATTACK:
        free = {rid: qualified for rid, _name, qualified, _why in free_choices(tr, session)}
        may = free.get(oid, False) and bool(session.view("combat")["reactions"]["current"])
        out.append(("copy", tr("roll.copy"), lambda: copy_attack(win, run, oid), oid in free))
        out.append(("free", tr("attack.free"), lambda: free_attack(win, run, oid), may))
        out += [(key.split(".")[-1], tr(key), do, oid in free) for key, do in attack_ways(win, run, oid)]
    elif kind == qc.STANDARD:
        row = sdr.row(session, tr, oid)
        for rid, name, number in row["with"] if row else ():
            label = tr("std.with_weapon", name=name, number="%+d" % number)
            out.append(("with:" + rid, label, lambda r=rid: copy_standard(win, oid, r, run), True))
    elif kind == qc.MANEUVER:
        out.append(("copy", tr("roll.copy"), lambda: copy_maneuver(win, oid), True))
        out.append(("cmb", tr("roll.copy_cmb"), lambda: copy_maneuver(win, oid, cmb=True), True))
    elif kind == qc.SKILL or kind == qc.BONUS and oid in SAVES:
        name = qc.state(session, tr, session.setting("language"), cell).name
        out.append(("copy", tr("roll.copy"), lambda: copy_check(win, qc.number(cell), name), True))
    return out


def context(win, widget, entries):
    """The right mouse button: entries = ((text key, action[, the words]), ...); widget.roll_menu() makes the menu (the
    tests too)."""
    def make():
        menu = QMenu(widget)
        widget.roll_actions = {}
        for key, do, *words in entries:
            widget.roll_actions[key] = menu.addAction(words[0] if words else win.tr(key))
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
