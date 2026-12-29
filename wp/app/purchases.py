"""The training purchase buttons (package 41 P5, owner decision 1): every training purchase that has a command
(wp/app/data/purchases.json), normal play (not the editor mode). Qt-free.
items() -> the purchases (id, param, choices source).
choices(session, pid) -> ((value, text), ...) for its parameter (stats, skills, weapons, languages, seeds), () for a
    purchase without one, None for a typed text.
offer(session, pid, value) -> (price or None, refusal or None): a dry run of the command on the open character (a
    pure function: nothing is stored); the price = the training it spends (the rule lives only in the command). Too
    little training: the price is still said (package 79b), the same command on a copy that has enough.
buy(session, pid, value) -> the Session result (journal, undo).
"""
import io
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "purchases.json")
TEXT = "text"
PLENTY = 10 ** 9                      # the training of the copy that only asks a price (not a rule)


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
    if src == "exchanges":                        # package 87A: the course of attention is bought for one of them
        from wp.model import attention
        return tuple((x, x) for x in attention.EXCHANGES)
    if src == "skills":
        return tuple((s.name, s.name) for s in ch.skills)
    if src == "weapons":                          # package 78: every node that can be trained, never an id
        from wp.app import mastery_data
        return mastery_data.choices(session)
    if src == "languages":
        return tuple((lg.lid, lg.name) for lg in ch.languages)
    if src == "seeds":
        return tuple((x.sid, x.name) for x in ch.seeds if not x.sprouted)
    if src == "spells":                           # package 42 P3
        return tuple((x.spid, x.name) for x in ch.spells)
    if src == "injuries":
        from wp.app import injury_words
        return tuple((x.jid, injury_words.said(session, x.name)) for x in ch.injuries)
    if src == "items":                            # package 55: the items that have a qualification (50 per level)
        from wp.model import items as itm
        return tuple((x.iid, x.name) for x in ch.items if itm.top_level(x) > 0)
    return ()


def with_nodes(session, pid, out):
    """A weapon training gets the catalog entries of a group that is not on the sheet yet (package 78)."""
    if item_choices(pid) == "weapons" and out.get("wid"):
        from wp.app import mastery_data
        out.update(mastery_data.node_params(session, out["wid"]))
    return out


def item_choices(pid):
    return next((x.get("choices") for x in ITEMS if x["id"] == pid), None)


def params(pid, value, session=None):
    p = item(pid).get("param")
    out = {p: value} if p else {}
    return with_nodes(session, pid, out) if session is not None else out


def offer(session, pid, value=""):
    from wp.commands import CommandError, dispatch
    ch = session.character
    if ch is None:
        return None, CommandError("no character", "no_character")
    if item(pid).get("param") and not value:
        return None, CommandError("choose first", "choose_first", values=(pid,))
    p = params(pid, value, session)
    try:
        r = dispatch(ch, pid, **p)
    except CommandError as e:
        return price_of(ch, pid, p), e
    return ch.training - r.state.training, None


def price_of(ch, command, p):
    """The training a command takes, asked on a copy with enough of it; None when something else refuses it."""
    from dataclasses import replace

    from wp.commands import CommandError, dispatch
    rich = replace(ch, training=PLENTY)
    try:
        r = dispatch(rich, command, **p)
    except CommandError:
        return None
    return PLENTY - r.state.training


def buy(session, pid, value=""):
    return session.dispatch(pid, **params(pid, value, session))
