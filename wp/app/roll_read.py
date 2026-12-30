"""What the program does with the result of the player's own throw (package 95R B4, C2-C4), without Qt. The rolls come from the chat of
Roll20 (wp/roll20/page.py READER) only while the setting "roll_read" is on; everything here is words beside the thrown button: nothing
is multiplied, no damage and no AC is counted from them.

A Press = what was thrown: the notes of its boxes (roll_line.py) in their order, the place of the mark, the line of the combat log.
arrived(...) -> a Mark: one Strike for each roll to hit ("18 + 5 = 23", hit or missed when the AC of the enemy is written, "Lucky!"),
and the confirmations to be thrown at once (the natural die lies in the crit range of that attack: RULES/combat.md "Reading")."""
from dataclasses import dataclass, field, replace
from typing import Any, NamedTuple, Optional, Tuple

from wp.app import roll_line as rl
from wp.app import roll_lines as rls
from wp.app import roll_text as rt
from wp.roll20 import page

SETTING = "roll_read"
ATTACK, CONFIRM, MISS, GIVES, PLAIN = "attack", "confirm", "miss", "gives", "plain"
HIT, MISSED = "hit", "miss"
HP_DIE = ("hp_die",)                   # the key of the die of a new level: its number goes into the window of the level
DOT = " \u00b7 "


class Press(NamedTuple):
    """One line that was sent."""
    kind: str = PLAIN
    key: Tuple[str, ...] = ()          # the button: ("attack", record), ("skill:x",) ...; () = no place of its own
    notes: Tuple[Any, ...] = ()        # roll_line.plan of the line
    lid: int = 0                       # its line of the combat log (0 = none)
    name: str = ""
    strike: int = 0                    # CONFIRM: which strike of that press
    more: Any = None                   # MISS: the percent; GIVES: what is given
    who: str = ""                      # a creature that throws ("" = the hero)
    hero: Any = None                   # Session.opened and the moment (in combat, round) of the press: the answer comes later
    moment: Any = None


@dataclass(frozen=True)
class Strike:
    said: str                          # "18 + 5 = 23"
    total: int
    words: Tuple[str, ...] = ()        # "Lucky!", "The crit is confirmed" ...
    hit: str = ""                      # "" = nobody has said it / hit / miss


@dataclass(frozen=True)
class Mark:
    strikes: Tuple[Strike, ...] = ()
    more: Tuple[str, ...] = ()         # "damage 9", what belongs to no strike
    lid: int = 0
    name: str = ""
    attack: bool = False


@dataclass
class State:
    """What is kept for one hero while the program runs; never saved."""
    owner: Any = None
    moment: Any = None                 # (in combat, round): another one = the marks are gone
    marks: dict = field(default_factory=dict)
    ac: Optional[int] = None
    fought: bool = False               # the AC was there in a fight: it goes with the end of it


def of(session):
    """The state of now: another hero = a new one; a new round takes the marks away, the end of a fight the AC of the enemy."""
    s, ch = getattr(session, "roll_state", None), session.character
    if s is None or s.owner != session.name:
        s = session.roll_state = State(session.name)
    moment = (bool(ch.in_combat), ch.combat_round) if ch is not None else None
    if s.moment != moment:
        s.moment, s.marks = moment, {}
    if ch is not None and ch.in_combat:
        s.fought = s.fought or s.ac is not None
    elif s.fought:
        s.ac, s.fought = None, False
    return s


def on(session):
    """Is anything read: the setting, and only with the throws going into Roll20."""
    return bool(session.setting(SETTING)) and session.setting("roll_target") == "roll20"


def mark(session, key):
    if not on(session) or session.character is None:
        return None
    m = of(session).marks.get(tuple(key))
    if m is not None and m.lid:                    # its press was taken back: the number goes with it
        line = session.fight_line(m.lid)
        return m if line is not None and not line.cancelled else None
    return m


def tail(session, key, number):
    """"+2 = 23": the number of a button with what its throw of this round gave."""
    m = mark(session, key)
    return "%s = %d" % (number, m.strikes[0].total) if m is not None and m.strikes else number


def of_creature(tr, session, cid):
    """What the newest throw of this creature gave in this round: "Bite: 15 + 2 = 17, Hit"; "" = nothing was read (package 96, point 7)."""
    if not on(session) or session.character is None:
        return ""
    found = [m for k, m in of(session).marks.items() if k[:2] == ("creature", cid)]
    return "%s: %s" % (found[-1].name, text_of(tr, found[-1])) if found else ""


def set_ac(session, value):
    of(session).ac = value


def can_read(text):
    """One message with the boxes of the looks with names; the old look has none."""
    return bool(rl.boxes(text)) and rl.boxes(text) == text.count("[[") and len(page.lines_of(text)) == 1


# ------------------------------------------------------------------ the words
def said(total, dice):
    """"18 + 5 = 23", "(3 + 5) + 4 = 12", "18"."""
    if not dice:
        return str(total)
    natural = sum(dice)
    shown = str(dice[0]) if len(dice) == 1 else "(%s)" % " + ".join(str(d) for d in dice)
    rest = total - natural
    if not rest:
        return shown if len(dice) == 1 else "%s = %d" % (shown, total)
    return "%s %s %d = %d" % (shown, "+" if rest > 0 else "-", abs(rest), total)


def text_of(tr, m):
    """The mark in one line: every strike with its words."""
    many, out = len(m.strikes) > 1, []
    for i, s in enumerate(m.strikes):
        words = ((tr("roll_read." + s.hit),) if s.hit else ()) + s.words
        out.append(("%d/%d: " % (i + 1, len(m.strikes)) if many else "") + ", ".join((s.said,) + words))
    return DOT.join(tuple(out) + m.more)


def short(tr, m):
    """What fits beside the button of the attack: "18 + 5 = 23, Hit"; of several strikes only the totals."""
    if len(m.strikes) > 1:
        return "/".join(str(s.total) for s in m.strikes)
    return text_of(tr, replace(m, more=()))


# ------------------------------------------------------------------ a result came
def threatens(row, dice):
    return bool(dice) and dice[0] >= row["crit_range"]


def confirm_text(tr, row, name="", fmt=rt.LABELS):
    """The throw that confirms: the same bonuses as that attack and the hint of the multiplier (RULES/combat.md "Crit")."""
    more, hint = rt.confirm_bonus(row), rt.crit_hint(row)
    parts = rt.lines_of(tr, row["hit_lines"]) + ([(tr("roll_read.confirm_part", n=row["crit_mult"]), hint)] if hint else [])
    parts += rt.lines_of(tr, row.get("confirm_lines") or ())            # queue task 65: feats and switches
    box = rt.number_box(row["to_hit"] + more, parts, rl.HIT, row, row["crit_range"])
    if fmt == rt.LINES:
        return rls.joined((rls.head(tr, name or row["name"]), rls.thrown(tr("roll.line.confirm"), box)))
    return "%s %s" % (tr("roll_read.confirm", name=rt.clean(name or row["name"])), box)


def _judged(total, ac):
    return "" if ac is None else HIT if total >= ac else MISSED


def arrived(tr, session, press, rolls):
    """(the Mark, the numbers of the strikes that threaten a crit). rolls: ((total, (face, ...)), ...) in the order of the notes."""
    state = of(session)
    if press.kind == CONFIRM:
        return _confirmed(tr, state, press, rolls), ()
    strikes, more, threats, rows = [], [], [], []
    for note, (total, dice) in zip(press.notes, rolls):
        if note.kind == rl.HIT and press.kind == ATTACK:
            if threatens(note.row, dice):
                threats.append(len(strikes))
            strikes.append(Strike(said(total, dice), total, (), _judged(total, state.ac)))
            rows.append(note.row)
        elif note.kind == rl.LUCKY:
            _lucky(tr, strikes, more, rows, note.row, total)
        elif note.kind == rl.HURT and press.kind == ATTACK:
            more.append(tr("roll_read.hurt", n=total))
        elif press.kind == MISS:
            strikes.append(Strike(said(total, dice), total, (), MISSED if total <= press.more else HIT))
        elif note.kind == rl.HURT and note.word and len(rolls) > 1:          # a damage of several kinds: each by its name
            more.append("%s %d" % (note.word, total))
        else:
            strikes.append(Strike(said(total, dice), total))
    m = Mark(tuple(strikes), tuple(more), press.lid, press.name, press.kind == ATTACK)
    if press.key and press.moment in (None, state.moment):       # a new round has begun since: only the log and the message
        state.marks.pop(press.key, None)            # the newest one stands last
        state.marks[press.key] = m
    return m, tuple(threats)


def _lucky(tr, strikes, more, rows, row, total):
    """The lucky die belongs to the strike with the same row; alone (its attack is not thrown) it is said by itself."""
    good = total >= row["lucky"]
    at = next((i for i, r in enumerate(rows) if r is row), None)
    if at is None:
        more.append(tr("roll_read.lucky", n=total) + (", " + tr("roll_read.lucky_yes") if good else ""))
    elif good:
        strikes[at] = replace(strikes[at], words=strikes[at].words + (tr("roll_read.lucky_yes"),))


def _confirmed(tr, state, press, rolls):
    """The confirmation is written beside its strike; the attack may be gone (a new round): then it is said alone."""
    total = rolls[0][0]
    hit = _judged(total, state.ac)
    words = (tr("roll_read.confirm_said", n=total),) + ((tr("roll_read.confirmed" if hit == HIT else "roll_read.unconfirmed"),) if hit else ())
    m = state.marks.get(press.key)
    if m is None or m.lid != press.lid or press.strike >= len(m.strikes):
        return Mark((Strike(said(*rolls[0]), total, words[1:]),), (), press.lid, press.name)
    strikes = tuple(replace(s, words=s.words + words) if i == press.strike else s for i, s in enumerate(m.strikes))
    m = state.marks[press.key] = replace(m, strikes=strikes)
    return m


def say_hit(session, key, hit):
    """The two small buttons: the player says it himself; only the word changes."""
    marks = of(session).marks
    m = marks.get(tuple(key))
    if m is None:
        return None
    marks[tuple(key)] = replace(m, strikes=tuple(replace(s, hit=hit) for s in m.strikes))
    return marks[tuple(key)]


def asks(session, m):
    """Do the two buttons stand beside it: one strike, the AC is not written and nobody has said it yet."""
    return m is not None and m.attack and len(m.strikes) == 1 and not m.strikes[0].hit and of(session).ac is None
