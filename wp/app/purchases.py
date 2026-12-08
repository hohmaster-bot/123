"""The training purchase buttons (package 41 P5, owner decision 1): every training purchase that has a command
(wp/app/data/purchases.json), normal play (not the editor mode). Qt-free.
items() -> the purchases (id, param, choices source).
choices(session, pid) -> ((value, text), ...) for its parameter (stats, skills, weapons, languages, seeds), () for a
    purchase without one, None for a typed text.
offer(session, pid, value) -> (price or None, refusal or None): a dry run of the command on the open character (a
    pure function: nothing is stored); the price = the training it spends (the rule lives only in the command).
buy(session, pid, value) -> the Session result (journal, undo).
"""
import io
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "purchases.json")
TEXT = "text"


def _load():
    with io.open(DATA, encoding="utf-8") as f:
        return json.load(f)


DEF = _load()
ITEMS = tuple(DEF["purchases"])


def items():
    return ITEMS


def item(pid):
    return next(x for x in ITEMS if x["id"] == pid)


def choices(session, pid):
    return source_choices(session, item(pid).get("choices"))


def source_choices(session, src):
    """((value, text), ...) of a choice source (stats, skills, weapons, languages, seeds, spells, injuries)."""
    ch = session.character
    if src is None:
        return ()
    if src == TEXT:
        return None
    if src == "stats":
        from wp.model.character import ABILITIES
        return tuple((a, a) for a in ABILITIES)
    if src == "skills":
        return tuple((s.name, s.name) for s in ch.skills)
    if src == "weapons":
        return tuple((e.weapon.name, e.title or e.weapon.name) for e in ch.weapons)
    if src == "languages":
        return tuple((lg.lid, lg.name) for lg in ch.languages)
    if src == "seeds":
        return tuple((x.sid, x.name) for x in ch.seeds if not x.sprouted)
    if src == "spells":                           # package 42 P3
        return tuple((x.spid, x.name) for x in ch.spells)
    if src == "injuries":
        return tuple((x.jid, x.name) for x in ch.injuries)
    if src == "items":                            # package 55: the items that have a qualification (50 per level)
        from wp.model import items as itm
        return tuple((x.iid, x.name) for x in ch.items if itm.top_level(x) > 0)
    return ()


def params(pid, value):
    p = item(pid).get("param")
    return {p: value} if p else {}


def offer(session, pid, value=""):
    from wp.commands import CommandError, dispatch
    ch = session.character
    if ch is None:
        return None, CommandError("no character", "no_character")
    if item(pid).get("param") and not value:
        return None, CommandError("choose first", "choose_first", values=(pid,))
    try:
        r = dispatch(ch, pid, **params(pid, value))
    except CommandError as e:
        return None, e
    return ch.training - r.state.training, None


def buy(session, pid, value=""):
    return session.dispatch(pid, **params(pid, value))
