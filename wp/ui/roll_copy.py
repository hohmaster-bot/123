"""Copying a roll (package 79b part E): the text of wp/app/roll_text.py to the clipboard and a short message. In combat
copying an attack IS the attack (one press: the text with the numbers of now, then use_attack, never counted twice); out
of combat it only copies. A refused attack copies nothing. The program rolls no dice."""
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QAbstractScrollArea, QMenu, QPushButton

from wp.i18n import abbreviations as ab
from wp.app import attack_rows as ar
from wp.app import gear_data
from wp.app import press_data as pd
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import roll_line as rl
from wp.app import roll_lines as rls
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import special_rows as sr
from wp.app import standard_rows as sdr
from wp.app import strikes as st
from wp.app import style_pick
from wp.app import throw_way as tw
from wp.ui import components as cp
from wp.ui import item_dialogs
from wp.ui import read_ui
from wp.ui import roll20_ui
from wp.ui import weapon_ask

SAVES = ("fort", "ref", "will")          # the numbers that are a roll of the player
MARK = "\u29c9"                            # the small "copy" sign of a row


def clipboard(win):
    """win.clipboard (the tests put their own there), else the one of the system."""
    return getattr(win, "clipboard", None) or QGuiApplication.clipboard()


def say(win, text, state=""):
    """What was done: no sign (package 87B: "copied" had the sign of a warning)."""
    from wp.ui import lite_mode
    from wp.ui.radial_window import WinHost
    mode = lite_mode.of(win)
    if mode is not None and mode.on:
        mode.lite.say(text, state)
    else:
        WinHost(win).say(text, state)


def put(win, text, what, press=None, line=False):
    """THE place of every copied roll; package 86 R: when the player chose it, the same text goes into Roll20. Package 95R: in the look
    with labels one press = one line with the name of the hero (a creature has said its own); press (roll_read.Press) = what was thrown, for the
    reading of its result; line = the press made the last line of the combat log."""
    text = message(win, text, press.who if press is not None else "")
    clipboard(win).setText(text)
    say(win, win.tr("roll.copied", what=what))
    if rr.on(win.session) and win.session.character is not None:
        roll20_ui.throw(win, text, what, read_ui.press_of(win, press or rr.Press(name=what), text, line))
    else:
        roll20_ui.throw(win, text, what)


def say_cast(win, ch, spell, name):
    """A cast without a throw is told too (the owner, 28 Dec 23:42): the name of the spell, its DC and caster level; only in the look with
    lines, the older looks never did."""
    if fmt(win.session) == rt.LINES and tw.copies(win.session):
        put(win, rls.cast(win.tr, ch, spell), name)


def message(win, text, who=""):
    """The finished text of a throw in the look of the setting; who = the creature that throws."""
    session = win.session
    if fmt(session) == rt.LINES:
        text = rls.finish(win.tr, text, who, rr.on(session))
    elif fmt(session) == rt.LABELS and session.character is not None:
        text = rl.whose(who or session.character.name or session.name or "", text)
    return ab.shown(text)


def fmt(session):
    return session.setting("roll_format")


def parts(session):
    return tuple(p for p in rt.PARTS if session.setting("roll_" + p))


def short(name, total):
    """"Athletics 1d20+7" of the message."""
    return "%s %s%s" % (name, rt.die(), "%+d" % total if total else "")


def attack_parts(session, alone=False):
    """The throws of an attack: with the damage apart the attack and the lucky one, else the ticks of the settings.
    alone = only those two whatever the setting (the circle "+5" of the wheel)."""
    if not alone and not st.apart(session):
        return parts(session)
    return tuple(p for p, key in ((rt.ATTACK, "roll_attack"), (rt.LUCKY, "roll_lucky_apart")) if session.setting(key))


def attack_of(tr, session, rid):
    return st.rows_of(tr, session, rid)


def made(session, command, params, before, in_log):
    """The attack just made is the one whose damage is thrown next (in combat the combat log says so itself)."""
    st.forget(session)
    if not in_log:
        session.plain_attack = (command, dict(params), before)


def shown_again(win):
    """The window draws the last attack anew where no command did it."""
    win.character_changed()


def _whole(win, moment, extra, both):
    """Package 87B: the damage thrown by the press of the attack: (its text, the switches in it); without both nothing."""
    if not both or moment is None:
        return "", ()
    return st.damage(win.tr, win.session, moment, extra)


def _paid_apart(win, run, name, sids):
    """Out of combat an attack is no command: what its damage costs is paid by the damage alone."""
    if not sids or not st.pay(win.session, sids):
        return True
    return (run or _run(win))("throw_damage", name=name, sids=sids).ok


def copy_attack(win, run, rid, way="", alone=False, both=False, extra=()):
    """run(command, **params) = the run of the page the press came from; way (package 83 E): aimed / aggressive; both (87B)
    = the damage at once; extra = the switches this press takes besides the ones that are on."""
    tr, session = win.tr, win.session
    alone = alone or both
    rows = st.rows_of(tr, session, rid, st.lit(session.character, extra), way)
    if not rows or not weapon_ask.loaded(win, run or _run(win), [r["weapon"] for r in rows if r["empty"]]):
        return None
    chosen, before = attack_parts(session, alone), session.character
    if way == pd.AIMED:
        chosen = chosen if not chosen or "lucky" in chosen else chosen + ("lucky",)
    mods = st.together_mods(tr, session, st.of_row(tr, session, "attack", rid))
    with rl.noted() as notes:
        hurt, sids = _whole(win, st.of_row(tr, session, "attack", rid, way=way), extra, both)
        text = rt.attack(tr, rows, fmt(session), chosen, mods)       # the text BEFORE the count goes on
    press = rr.Press(rr.ATTACK, (rr.ATTACK, rid), tuple(notes), name=rows[0]["name"])
    if way == pd.AGGRESSIVE and text:
        lines = fmt(session) == rt.LINES
        if lines:                                                    # the way stands in the name, as "aimed" does
            text, hurt = (rls.renamed(tr, x, [r["name"] for r in rows], way) for x in (text, hurt))
        text += rt.NL + (rls.said(tr("way.aggressive.text")) if lines else "%s: %s" % (rt.clean(tr("way.aggressive")), rt.clean(tr("way.aggressive.text"))))
    text = rt.NL.join(x for x in (text, hurt) if x)
    what = ", ".join(short(r["name"], r["to_hit"]) for r in rows)
    result, combat = None, session.view("combat")["in_combat"]
    params = dict({"rid": rid}, **({"way": way, "label": tr("way.aggressive")} if way else {}),
                  **({"sids": sids} if sids and combat else {}))
    if not combat and not _paid_apart(win, run, rows[0]["name"], sids):
        return None
    if not combat:
        made(session, st.ATTACK, params, before, False)
    if combat or not rows[0]["available"]:
        result = run("use_attack", **params)
        if not result.ok:
            session.plain_attack = None if not combat else session.plain_attack
            return result
    if both:
        st.thrown(tr, session)
    if text:
        put(win, text, what, press, combat)
    else:
        say(win, tr("roll.nothing"))
    if not combat:
        shown_again(win)
    return result


def press_attack(win, run, rid):
    """The attack button (the setting of the throws: wp/app/throw_way.py)."""
    if not tw.copies(win.session):
        rows = st.rows_of(win.tr, win.session, rid)
        if not weapon_ask.loaded(win, run, [r["weapon"] for r in rows if r["empty"]]):
            return None
        return run("use_attack", rid=rid)
    return copy_attack(win, run, rid)


# ------------------------------------------------------------------ the damage (package 87A M6a)
def throw_damage(win, run, moment, extra=(), only=None):
    """The damage of an attack: one text with everything ticked, one command that pays it. Out of combat a damage without
    a price only copies. only = the number of the one strike whose damage is thrown (package 87B: one of two weapons)."""
    tr, session = win.tr, win.session
    if moment is None:
        say(win, tr("strike.none"))
        return None
    with rl.noted() as notes:
        text, sids = st.damage(tr, session, moment, extra, instead=not st.apart(session) and moment.lid is not None,
                               only=only)
    if not text:
        say(win, tr("strike.no_hits"))
        return None
    combat, step = session.view("combat")["in_combat"], None
    gives = read_ui.gives(win, moment)
    if session.undo_command() == st.SPELL:
        step = session.step_mark()                 # the cast this throw belongs to
    if combat or st.pay(session, sids) or moment.ends:
        more = {"ends": moment.ends} if moment.ends else {}
        result = (run or _run(win))("throw_damage", name=moment.name, sids=sids, **more)
        if not result.ok:
            return None
        step = session.step_mark()
    what = "%s: %s" % (moment.name, st.button_text(tr, session, moment, extra) if not sids else tr("roll.word.damage"))
    put(win, text, what, rr.Press(rr.GIVES if gives else rr.PLAIN, (), tuple(notes), name=moment.name, more=(gives, step, "")), combat)
    st.forget(session)
    shown_again(win)
    return text


def row_damage(win, run, kind, oid, record="", extra=(), only=None, way=None):
    """The damage button of a row: of the last attack when it is that row, else the damage of the row as it is now."""
    session = win.session
    moment = st.last(win.tr, session)
    if not st.is_row(moment, kind, oid, record) or way is not None and st.double(moment) != (way == pd.DOUBLE):
        moment = st.of_row(win.tr, session, kind, oid, record, way or "")
    return throw_damage(win, run, moment, extra, only=only)


def after_press(win, run, moment, button):
    """A button under the last attack (package 87D N9): what it gives by a command, its own damage as a throw."""
    if button["formula"]:
        put(win, rt._roll(button["formula"], rt.clean(moment.name), rt.clean(button["name"]), fmt(win.session)), button["name"])
    r = (run or _run(win))("after_attack", where=button["where"], aid=button["aid"], lid=moment.lid or 0, iid=button["iid"])
    if r is not None and r.ok and button["again"]:         # package 88: the same roll to hit, the row does not go on
        rows = [h.row for h in moment.hits]
        with rl.noted() as notes:
            text = rt.attack(win.tr, rows, fmt(win.session), (rt.ATTACK,))
        name = "%s: %s" % (moment.name, button["name"])
        put(win, text, name, rr.Press(rr.ATTACK, (rr.ATTACK, moment.record or moment.oid), tuple(notes), name=name), True)
    if r is not None and r.ok and button["says"]:
        say(win, button["says"])
    return r


def last_damage(win, run):
    """A key, a cell and an item of a wheel: "damage of the last attack"."""
    return throw_damage(win, run, st.last(win.tr, win.session))


def free_choices(tr, session):
    """((record id, name, may be made, why not in words), ...): every attack possible now, for the reaction's menu."""
    out = []
    for r in ar.rows(session):
        if r["kind"] == "attack" and r["available"]:
            why = tr("attack.free_unqualified") if r["unqualified"] else ""
            out.append((r["id"], qm.attack_name(tr, r), not why, why))
    return qm.numbered(tr, out)


def free_attack(win, run, rid):
    """A free attack: one reaction, the roll without the iterative penalty, the series does not count it."""
    tr, session = win.tr, win.session
    row = ar.free_row(session, rid)
    if row is None or not weapon_ask.loaded(win, run, [row["weapon"]] if row["empty"] else []):
        return None
    named = dict(row, name=qm.attack_name(tr, dict(row, way=way_of(session, row))))
    with rl.noted() as notes:
        text, before = rt.attack(tr, [named], fmt(session), attack_parts(session)), session.character
    result = run("free_attack", rid=rid)
    if result.ok:
        made(session, st.FREE, {"rid": rid}, before, session.view("combat")["in_combat"])
    if result.ok and text:
        put(win, text, short(named["name"], named["to_hit"]), rr.Press(rr.ATTACK, (rr.ATTACK, rid), tuple(notes), name=named["name"]), True)
    return result


def way_of(session, row):
    from wp.app import mastery_data
    return mastery_data.way_name(session, row)


def attack_ways(win, run, rid):
    """The other ways of pressing an attack of a weapon (package 83 E1; 87B: with both weapons) as menu entries: (text key,
    action)."""
    both = ((("way.double", lambda: copy_attack(win, run, rid, pd.DOUBLE)),) if pd.double(win.session, rid) else ())
    return (("way.aimed", lambda: copy_attack(win, run, rid, pd.AIMED)),
            ("way.aggressive", lambda: copy_attack(win, run, rid, pd.AGGRESSIVE))) + both


def style_ways(win, run, iid):
    """Package 87B B-1.7: another trained style for the same weapon: at once, free, also in a fight."""
    return tuple(("style:" + gid, lambda g=gid: run("set_weapon_continues", iid=iid, group=g),
                  win.tr("style.now" if now else "style.use", name=name))
                 for gid, name, now in style_pick.options(win.session, iid))


def thing_ways(win, run, iid):
    """What the menu of a weapon offers besides the throws, the same in the list, the card, the wheel and a quick cell: its styles
    and "Parried with it" (package 94 C5)."""
    return style_ways(win, run, iid) + tuple(("parried", lambda x=it: item_dialogs.parried(win, x), win.tr("combat.parried", name=it.name))
                                             for it in gear_data.parry_weapons(win.session) if it.iid == iid)


def ask_style(win, run, iid):
    """The thing was just taken in the hand: with which style (two or more trained ones fit, none chosen yet)."""
    found = style_pick.to_ask(win.session, iid)
    if not found:
        return None
    got = win.ask_choice(win.tr("style.ask"), tuple((g, name) for g, name, _now in found), next(g for g, _n, now in found if now))
    return run("set_weapon_continues", iid=iid, group=got) if got else None


def copy_standard(win, mid, record="", run=None):
    """A press of a maneuver everybody has (package 83 E): the number without a weapon or with the armed thing."""
    tr, session = win.tr, win.session
    row = sdr.row(session, tr, mid)
    if row is None:
        return None
    look = fmt(session)
    text, total = sdr.text(tr, dict(row, lines=sdr.with_weapon(session, row, record)["lines"]) if look in rt.NAMED else row, record, look)
    if session.view("combat")["in_combat"]:
        result = (run or _run(win))("use_standard", mid=mid, record=record)
        if not result.ok:
            return None
    put(win, text, short(row["name"], total), rr.Press(key=(qc.STANDARD, mid), name=row["name"]), session.view("combat")["in_combat"])
    return text


def maneuver_of(session, mid, ch=None):
    return next((r for r in ar.rows(session, ch) if r["kind"] == "maneuver" and r["id"] == mid), None)


def copy_maneuver(win, mid, cmb=False, run=None, record="", alone=False, both=False, extra=()):
    """A press of a special attack or a maneuver (packages 80, 83 C): the text of now, then the command pays the price
    and, in combat, spends the actions and moves the iteration. record = the attack of the weapon pressed. A press that
    is refused copies nothing; out of combat a free one only copies."""
    tr, session = win.tr, win.session
    alone = alone or both
    row = maneuver_of(session, mid, st.lit(session.character, extra))
    if row is None:
        return None
    if not row["rows"]:
        (run or _run(win))("use_maneuver", mid=mid)       # it says why
        return None
    i = st.index_of(row, record)
    pair = [x for x in (row["rows"][i], row["seconds"][i]) if x is not None and row["roll"] != "none"]
    if not weapon_ask.loaded(win, run or _run(win), [x["weapon"] for x in pair if x["empty"]]):
        return None
    if row["targets"] and not cmb:
        n = ask_targets(win, row)
        if n is None:
            return None
        row = dict(row, targets=n)
    _name, to_hit, _damage, check = row["weapons"][i]     # the message names that weapon
    to_hit, sids, notes, done = row["rows"][i]["to_hit"], (), [], False
    if cmb:
        text = rt.combat_maneuver(tr, row["name"], [(n or tr("attack.unarmed"), c) for n, _h, _d, c in row["weapons"]], fmt(session))
        total = check
    else:
        named = st.maneuver_named(tr, dict(row, rows=[dict(r, with_lucky=alone or st.apart(session)) for r in row["rows"]]))
        mods = st.together_mods(tr, session, st.of_row(tr, session, "maneuver", mid, row["records"][i]))
        whole = st.of_row(tr, session, "maneuver", mid, row["records"][i], whole=True, targets=row["targets"])
        with rl.noted() as notes:
            text = rt.special(tr, named, i, fmt(session), attack_parts(session, alone), mods)
            hurt, sids = _whole(win, whole, extra, both)
        text = rt.NL.join(x for x in (text, hurt) if x)
        total = check if row["roll"] == "cmb" else to_hit
    combat, before = session.view("combat")["in_combat"], session.character
    params = dict({"mid": mid, "record": row["records"][i]}, **({"targets": row["targets"]} if row["targets"] else {}))
    if not combat and not _paid_apart(win, run, row["name"], sids):
        return None
    if combat and sids:
        params["sids"] = sids
    if sr.pays(row) or row["targets"] or not row["available"] or combat and (row["counts"] or row["actions"] or row["moves"]):
        result = (run or _run(win))("use_maneuver", **params)
        if not result.ok:
            return None
        done = True
    if not cmb:
        made(session, st.MANEUVER, {k: v for k, v in params.items() if k != "sids"}, before, combat)
        if both and hurt:
            st.thrown(tr, session)
    if text:
        kind = rr.ATTACK if any(n.kind == rl.HIT for n in notes) else rr.PLAIN
        put(win, text, short(row["name"], total) if row["roll"] != "none" else row["name"],
            rr.Press(kind, (rr.ATTACK, row["records"][i]), tuple(notes), name=row["name"]), done and combat)
    else:
        say(win, tr("roll.nothing"))
    if not combat:
        shown_again(win)
    return text


def ask_targets(win, row):
    """"How many targets": the last answer stands there already; None = closed, nothing happens."""
    most = st.most_targets(win.session)
    n = win.ask_int(row["name"], win.tr("strike.targets", most=most), row["targets"], lo=1)
    return None if n is None else max(1, min(most, int(n)))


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
    put(win, rt.check(tr, session, number, name, fmt(session)), short(name, int(session.view("sources", number=number)["total"])),
        rr.Press(key=(number,), name=name))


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
        weapon = next((r["weapon"] for r in ar.rows(session) if r["kind"] == "attack" and r["id"] == oid), "")
        out += [(key, text, do, True) for key, do, text in thing_ways(win, run, weapon)]
    elif kind == qc.STANDARD:
        row = sdr.row(session, tr, oid)
        for rid, name, number in row["with"] if row else ():
            label = tr("std.with_weapon", name=name, number="%+d" % number)
            out.append(("with:" + rid, label, lambda r=rid: copy_standard(win, oid, r, run), True))
    elif kind == qc.MANEUVER:
        out.append(("copy", tr("roll.copy"), lambda: copy_maneuver(win, oid), True))
        out.append(("cmb", tr("roll.copy_cmb"), lambda: copy_maneuver(win, oid, cmb=True), True))
    elif kind == qc.SPELL:
        from wp.ui import spell_damage_ui
        out += spell_damage_ui.extras(win, run, oid)
    elif kind == qc.SKILL or kind == qc.BONUS and oid in SAVES:
        name = qc.state(session, tr, session.setting("language"), cell).name
        out.append(("copy", tr("roll.copy"), lambda: copy_check(win, qc.number(cell), name), True))
    return out


def context(win, widget, entries):
    """The right mouse button: entries = ((text key, action[, the words]), ...); widget.roll_menu() makes the menu (the
    tests too)."""
    fresh = getattr(widget, "roll_entries", None) is None
    widget.roll_entries = tuple(entries)
    if not fresh:                          # the rows were drawn again: the menu is there already
        return

    def make(pos=None):
        from wp.ui import quick_drag
        menu = QMenu(widget)
        widget.roll_actions = {}
        source = getattr(widget, "quick_source", None)       # package 87B: "To the quick access"
        found = source.find(pos if pos is not None else QPoint()) if source is not None else []
        more = tuple(("quick:%d" % n, do, text) for n, (text, do) in enumerate(quick_drag.entries(win, found)))
        for key, do, *words in widget.roll_entries + more:
            widget.roll_actions[key] = menu.addAction(words[0] if words else win.tr(key))
            widget.roll_actions[key].triggered.connect(lambda _=False, run=do: run())
        widget.menu_shown = menu
        return menu

    def show(pos):
        menu = make(pos)
        if not win.quiet and widget.roll_actions:
            from wp.ui import ns_card
            ns_card.popup(win, widget, "", menu, pos)
    widget.roll_menu = make
    owner = widget.parentWidget()          # the right click on the inside of a table comes to the table (package 87B)
    asks = owner if isinstance(owner, QAbstractScrollArea) and owner.viewport() is widget else widget
    asks.setContextMenuPolicy(Qt.CustomContextMenu)
    asks.customContextMenuRequested.connect(show)


def button(win, do, parent=None):
    """The small copy sign of a row."""
    b = cp.kind(QPushButton(MARK, parent), "segment")
    b.setToolTip(win.tr("roll.copy_mark"))
    b.clicked.connect(lambda _=False: do())
    return b
