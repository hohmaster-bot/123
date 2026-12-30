"""The window side of the reading of the player's own throws (package 95R B3, B4, C): what happens when the numbers of a throw came back
(wp/roll20/client.read), and the button "Check the reading". The words and the numbers are made by wp/app/roll_read.py; here they go to
the message, to the line of the combat log and beside the button, the confirmation of a crit is thrown, and dice that change the hero
(temporary HP, healing) are written in within the step of their throw. Not read = one message, nothing else happens by itself."""
import io
import json
import os

from wp.app import roll_line as rl
from wp.app import roll_lines as rls
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import spell_reach as sreach
from wp.app import temp_given
from wp.i18n import abbreviations as ab
from wp.roll20 import client as cl
from wp.ui import components as cp

TRY_BONUS = 5                          # the check throws 1d20+5: a sum, so the total and the die are two numbers
CHECK_FILE = "roll20_check.txt"
HEAL, TEMP = "heal", "temp_hp"
GIVEN = (HEAL, TEMP)
NOTE = "note"                          # what a thing gives by dice: the note that waits for the typed number (package 73)


def press_of(win, press, text, line):
    """The press as it goes with its line: the notes in the order of the boxes, the line of the log it just made (line = a command ran)."""
    made = win.session.command_line() if line and win.session.character.in_combat else None
    notes = [n._replace(text=ab.shown(n.text)) for n in press.notes]
    return press._replace(notes=rl.plan(text, notes), lid=made.lid if made is not None else 0,
                          hero=win.session.opened, moment=rr.of(win.session).moment)


def gives(win, moment):
    """"heal" / "temp_hp" when this throw is for the hero himself and its number is to be written in, else "": "Cast" is always on
    himself, the last cast on others alone is not (package 95 N3)."""
    row = moment.hits[0].row
    what, case = row.get("gives") or ("", "")
    if what not in GIVEN or not possible(win):
        return ""
    if case == "self" or moment.kind != "spell":
        return what
    spid, who = getattr(win.session, "cast_for", ("", ()))
    return what if spid != moment.oid or sreach.HERO in who else ""


def possible(win):
    """Will a throw made now be read: the setting, the look with boxes, a game open in the window of Roll20. Else the old question stays."""
    return rr.on(win.session) and win.session.setting("roll_format") in rt.NAMED and win.roll20.state() == cl.READY


def refresh(win):
    win.character_changed()


def arrived(win, what, press, result):
    """The numbers of one own throw are here."""
    from wp.ui import roll_copy as rc
    tr, session = win.tr, win.session
    if session.character is None or session.opened is not press.hero:        # another hero is open: nothing of this is his
        return rc.say(win, tr("roll20.thrown", what=what))
    if session.taken_back(press.lid, press.more[1] if press.kind == rr.GIVES else None):
        return rc.say(win, tr("roll_read.undone", what=what))
    if press.kind == rr.GIVES:
        return _give(win, press, result.rolls)
    waits = getattr(win, "roll_waits", {}).pop(press.key, None)               # a window that waits for this number (package 101, A7)
    if waits is not None:
        try:
            waits(sum(n for n, _dice in result.rolls))
        except RuntimeError:                                                 # the window was closed meanwhile
            pass
    m, threats = rr.arrived(tr, session, press, result.rolls)
    said = tr("roll_read.said", name=press.name or what, sum=rr.text_of(tr, m))
    if press.lid:
        session.note_line(press.lid, said)
    rc.say(win, said)
    for i in threats:
        confirm(win, press, i)
    refresh(win)
    return m


def confirm(win, press, strike):
    """The confirmation of a crit goes into the chat at once: no action, no place in the row of attacks, no command, no clipboard."""
    from wp.ui import roll_copy as rc
    tr = win.tr
    rows = [n.row for n in press.notes if n.kind == rl.HIT]
    with rl.noted() as notes:
        text = rr.confirm_text(tr, rows[strike], fmt=win.session.setting("roll_format"))
    text = rc.message(win, text, press.who)
    name = tr("roll_read.confirm", name=rows[strike]["name"])
    more = press._replace(kind=rr.CONFIRM, notes=rl.plan(text, [n._replace(text=ab.shown(n.text)) for n in notes]), strike=strike, name=name)
    return win.roll20.throw(text, name, more)


def _give(win, press, rolls):
    """Temporary HP and healing: the number read is written in, one undo with its throw."""
    from wp.ui import roll_copy as rc
    kind, step, nid = press.more
    session, total = win.session, sum(n for n, _dice in rolls)
    if kind == NOTE:
        r = session.into_step(step, "run_trigger_action", nid=nid, typed=sum(sum(dice) or n for n, dice in rolls))
    elif kind == TEMP:
        r = temp_given.to_hero(session, getattr(session, "cast_for", ("", ()))[0], total, step)
    else:
        r = session.into_step(step, "restore", resource="hp", amount=max(0, total))
    said = win.tr("roll_read.temp" if kind == TEMP else "roll_read.healed", n=total)
    if press.lid:
        session.note_line(press.lid, "%s: %s" % (press.name, said))
    refresh(win)
    rc.say(win, said if r.ok else win.tr("roll_read.said", name=press.name, sum=total), "" if r.ok else cp.WARNING)
    return r


# ------------------------------------------------------------------ the button "Check the reading"
def check_line(tr):
    return rls.finish(tr, rt.d20(tr("roll_read.line"), TRY_BONUS, fmt=rt.LINES))


def tried(thrower, result):
    """What the check found, in words; the setting goes on only when the number was read."""
    win = thrower.win
    path = write_facts(win.session, result)
    good = result.kind == cl.OK and len(result.rolls) == 1 and bool(result.rolls[0][1])
    win.set_setting(rr.SETTING, good)
    if good:
        return win.tr("roll_read.ok", n=result.rolls[0][0])
    key = {cl.SHUT: "closed", cl.NO_TAB: "no_game", cl.NO_CHAT: "no_chat"}.get(result.kind, "not_read")
    return win.tr("roll_read." + key, file=path)


def write_facts(session, result):
    """roll20_check.txt in the data folder: counts and signs only, no text of the chat."""
    from wp.roll20 import page
    path = os.path.join(os.path.dirname(session.user_dir), CHECK_FILE)
    facts = {"result": result.kind, "why": result.why, "found": dict(result.facts), "rolls_read": len(result.rolls),
             "with_dice": sum(1 for _n, dice in result.rolls if dice), "signs": page.data()["selectors"]}
    try:
        with io.open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(facts, ensure_ascii=False, indent=1) + "\n")
    except OSError:
        pass
    return path
