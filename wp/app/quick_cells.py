"""The quick access panel (package 74, UI/DESIGN_SYSTEM.md 10.4 "like in an MMO"): the cells and what they hold. Qt-free.

The layout profile keeps quick_cells (how many), quick_columns (how many in a row) and quick_layout: a list of cells
{"kind", "id", "name"} ({} = an empty one). KINDS: command (data/quick_commands.json), macro (a quick button of the
player), status, spell, ability, item, skill, bonus (a number of the sheet), page, attack, maneuver, stance, set (quick_more.py). A profile without quick_layout is read with
the old quick buttons in its first cells, one after another, and with as many cells as they need: nothing is lost; the
first change of the panel saves it. The cells above the number are kept and come back with a larger one.

view(session) -> {"cells", "columns", "rows", "layout", "buttons"}; full(session) = the whole kept list; with_cell /
swapped / size_fields -> what to save (profile_set). hotkey(i, columns): 1..0 of the first row, Ctrl+1..0 of the second.
choices(session, tr, kind, text) -> ((id, name, hover), ...) for the chooser; state(session, tr, lang, cell) -> State: what
a cell shows. A cell never blocks: "dim" only says that the press will be refused or does nothing now."""
import io
import json
import os
import re
from typing import NamedTuple, Optional

from wp.app import icons as ic
from wp.app import lite_data as ld
from wp.app import number_tips as nt
from wp.app import spell_data as sd
from wp.app import spell_self
from wp.app import throw_rows as tw
from wp.app import status_add as sa
from wp.app import status_end as se
from wp.app import status_list as sl
from wp.app import ui_data
from wp.core import effects as ef
from wp.i18n import i18n
from wp.i18n import numbers as num

CLASSIC, LAYOUT = "classic", "quick_layout"
COMMAND, MACRO, STATUS, SPELL, ABILITY, ITEM, SKILL, BONUS, PAGE, ATTACK, MANEUVER, STANCE, STANDARD, SET, CREATURE, POOL = KINDS = (
    "command", "macro", "status", "spell", "ability", "item", "skill", "bonus", "page", "attack", "maneuver", "stance",
    "standard", "set", "creature", "pool")
MORE = (PAGE, ATTACK, MANEUVER, STANCE, STANDARD, SET, CREATURE, POOL)        # package 79: wp/app/quick_more.py
RESOURCE_GROUP = "resource:"           # a quick button under a resource (package 33) stays there
KEYS = "1234567890"                    # the keys of a row, in the order of the keyboard
SECOND = "Ctrl+"                       # the modifier of the second row
SID, FEAT, ACTIVE = "sid:", "feat", "/"
NUMBERS = ("attack_melee", "attack_ranged", "bab", "initiative", "cmb", "cmd", "fort", "ref", "will", "speed", "parry")
PLAIN = ("cmd", "speed")               # these numbers are not a bonus: no sign
LIMIT = 200
CELL = "cell"                          # the own picture of what a cell holds: image_for "cell:<kind>:<id>"
SHORT, INITIALS = 4, 3                 # letters of a short name: of one word, of several
TIP = 400                              # letters of the text in a hover
NL = "\n"


def load(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "quick_commands.json")):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


DATA = load()
COMMANDS = {c["id"]: c for c in DATA["commands"]}
RETIRED = {"last_crit": "quick.retired.last_crit"}         # a command that is gone: its cell looks empty and says why


# ------------------------------------------------------------------ the layout
def limits():
    return ui_data.profile_field_range(CLASSIC, "quick_cells")


def grid_buttons(session):
    """The quick buttons of the grid (package 34: without a resource group), by their order."""
    return sorted((b for b in session.app.quick_buttons if not str(b.get("group") or "").startswith(RESOURCE_GROUP)),
                  key=lambda b: (int(b.get("order") or 0), b["id"]))


def _cell(raw):
    """A cell as it is kept; a kind of a newer version and its extra fields stay (package 83 A7)."""
    c = dict(raw) if hasattr(raw, "keys") else {}
    if not c.get("kind") or not c.get("id"):
        return {}
    return dict(c, **{k: str(c.get(k) or "") for k in ("kind", "id", "name")})


def known(cell):
    """Does this version understand the cell? Unknown kinds and program ids are shown, never pressed (A7)."""
    kind, oid = cell.get("kind"), cell.get("id", "")
    if kind not in KINDS:
        return False
    if kind == COMMAND:
        return oid in COMMANDS
    if kind == BONUS:
        return oid in NUMBERS
    return not (kind == PAGE and oid.startswith("tab:")) or oid.split(":", 1)[1] in ld.TABS


def full(session, mode=CLASSIC):
    """Every kept cell, the ones above the shown number too."""
    saved = session.profile(mode).get(LAYOUT)
    if saved is None:                  # the old quick buttons
        return [_cell({"kind": MACRO, "id": b["id"], "name": b.get("label")}) for b in grid_buttons(session)]
    return [_cell(c) for c in saved]


def view(session, mode=CLASSIC):
    prof, kept = session.profile(mode), full(session, mode)
    lo, hi = limits()
    n = int(prof.get("quick_cells") or 0)
    if prof.get(LAYOUT) is None:
        n = max(n, len(kept))
    n = max(lo, min(hi, n))
    cols = max(1, min(n, int(prof.get("quick_columns") or n)))
    return {"cells": n, "columns": cols, "rows": (n + cols - 1) // cols, "layout": tuple((kept + [{}] * n)[:n]),
            "buttons": tuple((b["id"], b.get("label") or b["id"], int(b.get("cost_actions") or 0))
                             for b in grid_buttons(session))}


def with_cell(session, i, cell):
    out = full(session)
    out += [{}] * (i + 1 - len(out))
    out[i] = _cell(cell or {})
    return out


def swapped(session, i, j):
    out = full(session)
    out += [{}] * (max(i, j) + 1 - len(out))
    out[i], out[j] = out[j], out[i]
    return out


def size_fields(session, cells, columns):
    """The profile fields of a new size (within the limits); the kept cells are saved with it."""
    lo, hi = limits()
    n = max(lo, min(hi, int(cells)))
    return {"quick_cells": n, "quick_columns": max(1, min(n, int(columns))), LAYOUT: full(session)}


def columns_for(cells, rows):
    rows = max(1, min(int(cells), int(rows)))
    return (int(cells) + rows - 1) // rows


def hotkey(i, columns):
    row, col = divmod(i, max(1, columns))
    if col >= len(KEYS) or row > 1:
        return ""
    return (SECOND if row else "") + KEYS[col]


# ------------------------------------------------------------------ the things of the character
def _by(rows, key, value):
    return next((x for x in rows if getattr(x, key) == value), None)


def find_status(session, ref):
    """The status of the sheet a cell means: its own record, or the one a catalog / spell status made."""
    ch = session.character
    if ref.startswith(SID):
        return _by(ch.statuses, "sid", ref[len(SID):])
    return _by(ch.statuses, "source", ref)


def status_entry(session, ref):
    """(the catalog entry, its source) of a status that is not on the sheet yet, or None."""
    if ref.startswith("catalog:"):
        e = ui_data.catalog_entry(session, "statuses", ref[len("catalog:"):])
        return (e, "") if e else None
    if not ref.startswith(spell_self.SOURCE):
        return None
    eid = ref[len(spell_self.SOURCE + "spellcat_"):]
    for sid in (eid, eid.rpartition("_")[0]):
        e = ui_data.catalog_entry(session, "spells", sid) if sid else None
        got = next(((ent, src) for ent, src in spell_self.statuses(e) if src == ref), None) if e else None
        if got:
            return got
    return None


def ability(session, ref):
    """(the ability, its active or None, its on / off status or None) of a cell; None when the sheet has it no more."""
    fid, _sep, aid = ref.partition(ACTIVE)
    f = _by(session.character.feats, "fid", fid)
    if f is None:
        return None
    a = _by(getattr(f, "actives", ()), "aid", aid) if aid else None
    if aid and a is None:
        return None
    sid = next((b.split(":", 1)[1] for b in f.brought if b.startswith("statuses:")), "")
    return f, a, _by(session.character.statuses, "sid", sid) if sid else None


def button_of(session, sid):
    """(ability, its button) that switches this status on and off, or None (package 88)."""
    return next(((f.fid, a.aid) for f in session.character.feats for a in getattr(f, "actives", ()) if a.toggle and a.add_status == sid), None)


def active_hover(session, f, a):
    """The live numbers of an active (what it asks): the same as its button among the reminders."""
    from wp.model import actives
    return actives.hover(session.character, f, a)


def knows(session, spid):
    return _by(session.character.spells, "spid", spid) is not None


def item(session, iid):
    return _by(session.character.items, "iid", iid)


def macro(session, bid):
    return next((b for b in session.app.quick_buttons if b.get("id") == bid), None)


def number(cell):
    """The id of the Sources view of a skill / a base bonus."""
    return ("skill:" if cell["kind"] == SKILL else "") + cell["id"]


# ------------------------------------------------------------------ the chooser
def _statuses(session, text):
    ch = session.character
    seen, out = set(), []
    for s in ch.statuses:
        if sa._fits({"name": s.name}, text):
            out.append((SID + s.sid, s.name, s.note))
            seen.add(s.source)
    for page in (sa.BASIC, sa.OWN, sa.CATALOG) + ((sa.SPELLS,) if str(text).strip() else ()):
        for key, name, hover, _entry, source in sa.rows(session, page, text):
            if (source or key) not in seen:
                out.append((source or key, name, hover))
    return out


def _abilities(ch):
    """Every ability of the sheet (package 87B: one with only a text too: its press shows the text)."""
    for f in ch.feats:
        for a in getattr(f, "actives", ()):
            yield f.fid + ACTIVE + a.aid, a.name or f.title, a.text or f.text
        if not f.actives or any(b.startswith("statuses:") for b in f.brought):
            yield f.fid, f.title or f.fid, f.text


def choices(session, tr, kind, text="", skill_name=None):
    ch = session.character
    if kind == COMMAND:
        rows = [(c["id"], tr(c["title"]), "") for c in DATA["commands"]]
    elif kind == MACRO:
        rows = [(b["id"], b.get("label") or b["id"], "") for b in session.app.quick_buttons]
    elif kind in MORE:
        from wp.app import quick_more
        rows = quick_more.rows(session, tr, kind)
    elif ch is None:
        rows = []
    elif kind == STATUS:
        return tuple(_statuses(session, text)[:LIMIT])
    elif kind == SPELL:
        rows = [(spid, name, sp.text) for spid, name, _circle, _school, sp in sd.known_rows(session)]
    elif kind == ABILITY:
        rows = list(_abilities(ch))
    elif kind == ITEM:
        rows = [(it.iid, it.name, it.text) for it in ch.items]
    elif kind == SKILL:
        rows = [(s[0], (skill_name or (lambda _t, n: n))(tr, s[0]), "") for s in session.view("skills")]
    else:
        rows = [(n, nt.number_title(tr, n), "") for n in NUMBERS if _total(session, n) is not None]
    return tuple(r for r in rows if sa._fits({"name": r[1]}, text))[:LIMIT]


# ------------------------------------------------------------------ what a cell shows
class State(NamedTuple):
    name: str
    count: str = ""                    # the corner: charges, a quantity, rounds, a bonus
    dim: bool = False                  # a cooldown, nothing left, refused now
    active: bool = False               # a status that is on
    why: str = ""                      # why it is dimmed
    text: str = ""                     # the hover under the name
    picture: Optional[str] = None      # the file of the own picture
    icon: str = ""                     # a line picture: the path data
    slot: str = ""                     # an item: the line picture of its slot type
    gone: bool = False                 # the open character has no such thing
    unknown: bool = False              # a kind or an id of a newer version (A7)
    mark: str = ""                     # package 79b: a small picture code (wp/app/icons.py), before `slot`
    stamp: tuple = ()                  # package 84: (form, colour) of the brand of the thing
    rank: str = ""                     # package 94B: a skill: "advanced" / "specialised", the frame of its cell


def short(name):
    """The short name of a cell without a picture: the first letters of the words, or the beginning of the only one."""
    every = re.findall(r"\w+", str(name))
    words = [w for w in every if len(w) > 1] or every
    if len(words) > 1:
        return "".join(w[0].upper() for w in words[:INITIALS])
    return (words[0] if words else str(name))[:SHORT]


def _total(session, nid):
    try:
        return int(session.view("sources", number=nid)["total"])
    except Exception:                  # noqa: BLE001 - this character has no such number
        return None


def refusal(session, lang, steps):
    """Why the first refused step of a command (a dry run, nothing is kept) would be refused now; "" = it works."""
    from wp.commands import CommandError, dispatch
    from wp.rules_data import rules as rd
    ch = session.character
    if ch is None:
        return ""
    try:
        with rd.using(ch):
            for command, params in steps:
                ch = dispatch(ch, command, **params).state
    except CommandError as e:
        return i18n.text_for(e, lang)
    except Exception:                  # noqa: BLE001 - a broken macro: the press says what is wrong
        return ""
    return ""


def _used(session, tr, kind, owner):
    """(the corner text, dim, why) of the charges and the cooldown of a thing."""
    from wp.model import usage as us
    have, (cool, _full) = us.charges(kind, owner), us.cooldown(kind, owner)
    if cool > 0:
        return ("" if have is None else str(have[0])), True, tr("quick.cooldown", n=cool)
    if have is None:
        return "", False, ""
    return str(have[0]), have[0] <= 0, tr("quick.no_charges") if have[0] <= 0 else ""


def picture_id(cell):
    return "%s:%s" % (cell["kind"], cell["id"])


def _picture(session, kind, oid):
    from wp.settings import images
    path, _why = images.image_of(session.app, kind, oid, session.user_dir)
    return None if path == images.PLACEHOLDER else path


def own_picture_of(session, kind, oid):
    """The own picture of a status, an ability, an item."""
    return _picture(session, kind, oid)


def own_picture(session, cell):
    """The own picture of what a cell holds (package 87B: a technique shows it everywhere)."""
    return _picture(session, CELL, picture_id(cell))


def spell_picture(session, spid):
    """Package 84: the picture of a spell is set at the spell; one chosen in a cell before still shows."""
    return _picture(session, SPELL, spid) or _picture(session, CELL, "%s:%s" % (SPELL, spid))


def _command(session, tr, lang, cell):
    c = COMMANDS.get(cell["id"])
    if c is None:
        return None
    why = refusal(session, lang, [(c["command"], c.get("params", {}))]) if c["how"] == "run" else ""
    if c["how"] == "session" and not getattr(session, "can_" + c["command"])():
        why = tr("quick.nothing")
    return State(tr(c["title"]), dim=bool(why), why=why, icon=c.get("icon", ""))


def _macro(session, tr, lang, cell):
    b = macro(session, cell["id"])
    if b is None:
        return None
    steps = list(b.get("macro") or ()) or ([b["action"]] if b.get("action") else [])
    why = refusal(session, lang, [(s["command"], dict(s.get("params", {}))) for s in steps])
    return State(b.get("label") or b["id"], dim=bool(why), why=why,
                 picture=_picture(session, "quick_button", b["id"]))


def _status(session, tr, lang, cell):
    st = find_status(session, cell["id"])
    if st is None:
        if cell["id"].startswith(SID) or status_entry(session, cell["id"]) is None:
            return None
        entry = status_entry(session, cell["id"])[0]
        return State(entry["name"], text=str(entry.get("text") or entry.get("description") or ""))
    left, dim, why = _used(session, tr, STATUS, st)
    count = str(st.remaining) if st.active and st.duration == se.TICKS else left
    text = NL.join(sl.effect_lines(tr, session.character, ef.effects_of(st), st.name))
    if st.strike:                          # package 87A M6c: a switch of the damage says what it does and why it does nothing
        from wp.app import strikes
        text = strikes.describe(tr, session.character, strikes.stk.solved(session.character, st))
        idle = strikes.idle(tr, session, st)
        return State(ef.shown_name(st), count, bool(idle), st.active, idle, text, _picture(session, STATUS, st.sid))
    return State(ef.shown_name(st), count, dim and not st.active, st.active, why if not st.active else "", text,
                 _picture(session, STATUS, st.sid))


def _spell(session, tr, lang, cell):
    sp = _by(session.character.spells, "spid", cell["id"])
    if sp is None:
        return None
    o = ui_data.cast_offer(session, spid=sp.spid)
    count = str(o["cantrips"][0]) if not o["circle"] and o["cantrips"] else ""
    why = i18n.text_for(o["refusal"], lang) if o["refusal"] is not None else ""
    return State(sp.name, count, bool(why), why=why, text=sp.text, picture=_picture(session, SPELL, sp.spid))


def _ability(session, tr, lang, cell):
    got = ability(session, cell["id"])
    if got is None:
        return None
    f, a, st = got
    pic = _picture(session, FEAT, f.fid)
    if a is not None:
        left = active_hover(session, f, a).get("charges")
        why = refusal(session, lang, [("use_active", {"fid": f.fid, "aid": a.aid})])
        save = active_hover(session, f, a).get("save")
        said = tuple(x for x in (tw.save_words(tr, *save) if save else "", a.text or f.text) if x)     # package 87B
        return State(a.name or f.title, "" if not left else str(left[0]), bool(why), why=why, text="\n".join(said),
                     picture=pic)
    if st is not None:
        count, dim, why = _used(session, tr, STATUS, st)
        if st.active and st.duration == se.TICKS:
            count = str(st.remaining)
        return State(f.title or f.fid, count, dim and not st.active, st.active, "" if st.active else why, f.text, pic)
    count, dim, why = _used(session, tr, FEAT, f)
    return State(f.title or f.fid, count, dim, why=why, text=f.text, picture=pic)


def _item(session, tr, lang, cell):
    from wp.app import gear_data as gd
    it = item(session, cell["id"])
    if it is None:
        return None
    gear = session.view("items")["gear"]
    count, dim, why = _used(session, tr, ITEM, it)
    if it.iid in gear["expendable"]:
        if not count or it.quantity <= 0:
            count = str(it.quantity)
        if it.quantity <= 0:
            dim, why = True, tr("quick.none_left")
    on = bool(it.activated or it.equipped or it.in_hands)
    from wp.app import does, org_data
    said = "; ".join(does.parts(tr, session.character, it, does.statuses(session),       # package 86 F3
                                it.effects_on if it.activated else it.effects_off))
    text = NL.join(x for x in (tr("gear.hover.does", list=said) if said else "", it.text) if x)
    return State(it.name, count, dim, on, why, text, gd.picture(session, it.iid), mark=ic.thing(session, it, gear),
                 stamp=org_data.stamp(session, it.iid))


RANKS = {"advanced": "advanced", "specialized": "specialised"}       # the tier of a skill -> the frame of its cell


def _number(session, tr, lang, cell):
    n = _total(session, number(cell))
    if n is None:
        return None
    name = cell["name"] if cell["kind"] == SKILL else nt.number_title(tr, cell["id"])
    return State(name, num.signed(n) if n and cell["id"] not in PLAIN else str(n),
                 text=NL.join(nt.breakdown(tr, session, session.view("sources", number=number(cell)))),
                 rank=RANKS.get(next((s[1] for s in session.view("skills") if s[0] == cell["id"]), ""), "") if cell["kind"] == SKILL else "")


_SHOW = {COMMAND: _command, MACRO: _macro, STATUS: _status, SPELL: _spell, ABILITY: _ability, ITEM: _item, SKILL: _number,
         BONUS: _number}


def state(session, tr, lang, cell):
    """What the cell shows now; None for an empty cell. A thing the open character has not is dimmed, never lost."""
    if not cell:
        return None
    if not known(cell):
        text = tr(RETIRED.get(cell["id"], "quick.unknown"))
        return State("" if cell["id"] in RETIRED else text, dim=True, why=text, gone=True, unknown=True)
    got = None
    if cell["kind"] in MORE:
        from wp.app import quick_more
        got = quick_more.state(session, tr, cell)
    elif session.character is not None or cell["kind"] in (COMMAND, MACRO):
        got = _SHOW[cell["kind"]](session, tr, lang, cell)
    if got is None:
        return State(cell["name"] or cell["id"], dim=True, why=tr("quick.gone"), gone=True)
    own = spell_picture(session, cell["id"]) if cell["kind"] == SPELL else _picture(session, CELL, picture_id(cell))
    return got._replace(picture=own) if own else got


def hover(tr, cell, st, key=""):
    """The hover of a filled cell: the name, what it holds, the key, the text, why it is dimmed."""
    if st.unknown:
        return st.name
    head = tr("quick.tip", name=st.name, kind=tr("quick.kind." + cell["kind"]))
    if st.count and cell["kind"] in (SKILL, BONUS):
        head = tr("quick.tip_number", name=st.name, value=st.count)
    return NL.join(x for x in (head, tr("quick.tip_key", keys=key) if key else "", st.text[:TIP], st.why) if x)
