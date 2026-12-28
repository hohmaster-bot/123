"""The rows of the new main screen that come from data (package 94 B.7, B.8), without Qt.

attack_row(session, tr) -> the first row of the attacks: the stance (one switch over the stance feats and the styles), the families
    of one-at-a-time buttons (data/main_mechanics.json "switches"), the extra damage of an attack (Status.strike), the abilities
    marked "attack"; only what the hero has and the weapons in his hands can use.
combat_row(session, tr) -> the third row of the actions: the same for the mark "combat".
status_keys(session) -> the statuses these rows show already (the block of the statuses leaves them out).
marked(session) -> {(ability, button)}: what stands in a row (the list of abilities does not repeat it).
Mech.kind: "stance" (options, a press = set_active_stance), "family" (options, a press = switch_one), "press" (use_active), "strike"
    (a status switched on and off). Mech.why = why it cannot be pressed now ("" = it can)."""
import json
from pathlib import Path
from typing import NamedTuple, Tuple

from wp.app import strikes as st
from wp.i18n import numbers as num
from wp.model import actives as ac
from wp.model import class_view as cv
from wp.model import strike as stk
from wp.rules_data import rules as rd

ATTACK, COMBAT = "attack", "combat"
STANCE, FAMILY, PRESS, STRIKE = "stance", "family", "press", "strike"
DASH = "\u2014"

with open(Path(__file__).parent / "data" / "main_mechanics.json", encoding="utf-8") as _f:
    _DATA = json.load(_f)
SWITCHES, PRESSES, NAMES = _DATA["switches"], _DATA["presses"], _DATA["names"]


class Option(NamedTuple):
    key: str
    name: str
    on: bool = False
    why: str = ""
    words: str = ""
    fid: str = ""
    aid: str = ""
    sid: str = ""                      # the status it switches on
    gives: str = ""                    # the size of its bonus ("+4"), shown at the right of its name


class Mech(NamedTuple):
    key: str
    kind: str
    name: str
    on: bool = False
    why: str = ""
    tip: str = ""
    options: Tuple[Option, ...] = ()
    fid: str = ""
    aid: str = ""
    sid: str = ""
    n: int = 0                         # how many times it runs already


def _have(ch):
    """{"<ability>:<button>": (feat, button)} of the sheet, by the catalog id of the ability."""
    from wp.model import stance_view as stv
    out = {}
    for f in ch.feats:
        for a in getattr(f, "actives", ()) or ():
            if stv.reached(ch, f):
                for fid in (f.fid, cv.base_id(f)):          # "..._2" may be an id of its own, not a second copy (package 94B)
                    out.setdefault("%s:%s" % (fid, a.aid), (f, a))
    return out


def refused(tr, ch, f, a):
    """Why the button would be refused now, in words; "" = it works (a dry run of the command)."""
    got = ac.hover(ch, f, a)
    return tr("reason." + got["refused"], values=tuple(got["values"])) if got["refused"] else ""


def _stance(session, tr):
    ch = session.character
    view = session.view("combat")["stance"]
    if not view.stances:
        return None
    options = [Option("", DASH, not view.active, "", tr("stance.none_words"))]
    texts = {f.fid: f.text for f in ch.feats}
    for e in view.stances:
        why = "" if not e.need else (tr("maneuver.reason.no_matching_weapon") if e.need == "weapon"
                                     else tr("maneuver.reason.group_level_%d" % e.need))
        options.append(Option(e.fid, e.title, e.active, why, str(texts.get(e.fid, "")).split("\n")[0]))
    now = next((o.name for o in options[1:] if o.on), DASH)
    return Mech("stance", STANCE, "%s: %s" % (tr("main.switch.stance"), now), bool(view.active), "", tr("defense_row.tip_stance"), tuple(options))


def _gives(ch, f):
    """The number "bonus" of an ability, with its sign."""
    got = next((n for n in f.numbers if n.nid == "bonus"), None)
    value = cv.formula_value(ch, got.formula) if got is not None else 0
    return num.signed(int(value)) if value else ""


def _family(session, tr, data, have):
    ch, options = session.character, []
    for m in data["members"]:
        if m in have:
            f, a = have[m]
            on = bool(ac.running(ch, a.add_status))
            options.append(Option(m, f.choice or f.title or a.name, on, "" if on else refused(tr, ch, f, a), a.text or f.text.split("\n")[0], f.fid, a.aid, a.add_status,
                                  _gives(ch, f)))
    if not options:
        return None
    now = ", ".join(o.name for o in options if o.on) or DASH
    first = Option("", DASH, not any(o.on for o in options), "", tr("main.switch.off_words"))
    return Mech(data["id"], FAMILY, "%s: %s" % (tr("main.switch." + data["id"]), now), any(o.on for o in options), "",
                "\n".join(o.words for o in options if o.on), (first,) + tuple(options))


def _press(session, tr, key, have, twice):
    ch, (f, a) = session.character, have[key]
    run = ac.running(ch, a.add_status) if a.add_status else ()
    n = max([s.stacks or 1 for s in run], default=0)
    name = tr(NAMES[key]) if key in NAMES else a.name
    if name in twice:
        name = "%s (%s)" % (name, f.title)
    hover = ac.hover(ch, f, a)
    why = "" if a.toggle and run else refused(tr, ch, f, a)
    words = [a.text or f.text] + ["%s: %s" % x for x in hover["numbers"]]
    return Mech(key, PRESS, name + (" \u00d7%d" % n if n > 1 else ""), bool(run), why, "\n".join(x for x in words if x), (), f.fid, a.aid, a.add_status, n)


def _targets(session, tr):
    from wp.app import attack_rows as ar
    rows = ar.rows(session)
    return ([st._hit(r).target for r in rows if r["kind"] in ("attack", "off") and r["available"]]
            + [st._hit(e, r["id"]).target for r in rows if r["kind"] == "maneuver" for e in r["rows"]])


def strikes(session, tr):
    """The extra damage and the other switches of an attack; one no weapon in the hands can use is not there (rule 5)."""
    ch, out = session.character, []
    with rd.using(ch):
        found = [s for s in stk.switches(ch) if not s.strike.get("covered_by")]
        if not found:
            return ()
        fit = _targets(session, tr)
        for s in found:
            if fit and all(stk.unfit(ch, s, t) for t in fit):
                continue
            on = bool(s.active)
            why = st.why_words(tr, ch, s, stk.grey(ch, ch, s))
            name = s.name
            if stk.addon(s) and not stk.number(s, "hit") and st.add_text(s) != "0":
                name = tr("main.damage", n="+" + st.add_text(s))
            tip = "\n".join(x for x in (s.name, st.describe(tr, ch, s), why) if x)
            out.append(Mech("strike:" + s.sid, STRIKE, name, on, "" if on else why, tip, (), "", "", s.sid))
    return tuple(out)


def _marked(session, tr, where, gone=frozenset()):
    ch = session.character
    have = _have(ch)
    out = [m for m in (_family(session, tr, d, have) for d in SWITCHES if d["main"] == where and not set(d["members"]) & gone) if m is not None]
    names = [m.name for m in ch.maneuvers]
    mine = [k for k, w in PRESSES.items() if w == where and k in have and k not in gone]
    return out + [_press(session, tr, k, have, names) for k in mine]


def _elsewhere(session):
    """What stands in the row of the class (package 94B, class_row.py) or only in "Possible now"."""
    from wp.app import class_row
    return class_row.keys(session) | class_row.ONLY_NOW


def stance(session, tr):
    """The stance of now (package 94B K9: it belongs to the row of the modes), or None."""
    return _stance(session, tr) if session.character is not None else None


def attack_row(session, tr):
    """What else changes an attack: the extra damage and the marked buttons that no class row holds."""
    ch = session.character
    if ch is None:
        return ()
    with rd.using(ch):
        marks = _marked(session, tr, ATTACK, _elsewhere(session))
    return tuple(list(strikes(session, tr)) + marks)


def combat_row(session, tr):
    ch = session.character
    if ch is None:
        return ()
    with rd.using(ch):
        return tuple(_marked(session, tr, COMBAT, _elsewhere(session)))


def marked(session):
    ch = session.character
    if ch is None:
        return frozenset()
    from wp.app import class_row
    keys = (set(PRESSES) | {m for d in SWITCHES for m in d["members"]}) - class_row.ONLY_NOW | class_row.keys(session)
    return frozenset((f.fid, a.aid) for k, (f, a) in _have(ch).items() if k in keys)


def status_keys(session):
    """The sids that stand in the row of the attacks: what changes an attack is not repeated among the statuses."""
    ch = session.character
    if ch is None:
        return frozenset()
    from wp.app import class_row
    keys = {k for k, w in PRESSES.items() if w == ATTACK and k not in class_row.ONLY_NOW} | {m for d in SWITCHES if d["main"] == ATTACK for m in d["members"]}
    sids = {a.add_status for k, (_f, a) in _have(ch).items() if k in keys and a.add_status}
    return frozenset(sids | class_row.status_ids(session) | {s.sid for s in ch.statuses if s.strike})


def signed(n):
    return num.signed(int(n)) if n else "+0"
