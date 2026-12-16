"""The data of the dialog "+ Status" (package 72 C, owner 2026-12-17; RULES/buffs.md "How a status starts"). Qt-free.

PAGES: basic (the basic conditions), catalog (every other shipped status), spells (the statuses of the spells and powers
of the catalog, a spell without a status block as a plain one), own (the player's catalog), new (make one here).
rows(session, page, text) -> ((key, name, hover text, entry, source), ...) filtered by the typed text, at most LIMIT.
own_entry(...) -> the catalog-like entry of a status made in the dialog; its effects are checked by the effect form of
    the effect editor (EffectFormError), so a broken formula never reaches the sheet.
own_ref(ch, name) -> its source ref.
aftermaths(session) -> ((status id, name), ...): what can start when the new one ends (package 56).
"""
from wp.app import spell_self
from wp.app import status_end as se
from wp.app import status_window as sw
from wp.catalog import store as cs
from wp.model import effect_form as ef
from wp.model.effect_form import EffectFormError  # noqa: F401 (the dialog catches it)
from wp.model import status_kinds as sk

BASIC, CATALOG, SPELLS, OWN, NEW = "basic", "catalog", "spells", "own", "new"
PAGES = (BASIC, CATALOG, SPELLS, OWN, NEW)
LIMIT = 200                            # rows of one page (the spell catalog has thousands: the search narrows them)


def _fits(e, text):
    t = str(text or "").strip().lower()
    return not t or t in str(e.get("name", "")).lower() or t in str(e.get("name_en", "")).lower()


def _page_of(e, shipped):
    k = sk.entry_kind(e, shipped)
    return k if k in (sk.BASIC, sk.OWN) else CATALOG


def rows(session, page, text=""):
    if page == NEW or session.character is None:
        return ()
    if page == SPELLS:
        out = []
        for e, _layer in cs.merged(session.catalog("spells")):
            if _fits(e, text):
                out += [("%s" % ent["id"], ent["name"], "%s. %s" % (e["name"], ent.get("text") or ""), ent, src)
                        for ent, src in spell_self.statuses(e)]
            if len(out) >= LIMIT:
                break
        return tuple(out[:LIMIT])
    from wp.model import aftermath
    out = []
    for e, _layer in cs.merged(session.catalog(sw.KIND)):
        if _page_of(e, aftermath.catalog_entry(e["id"]) is not None) == page and _fits(e, text):
            out.append(("catalog:" + e["id"], e["name"], str(e.get("text") or e.get("description") or ""), e, ""))
    return tuple(out[:LIMIT])


def end_of(entry):
    """What the end field shows for a ready status: its own rounds or its own end; nothing named = by hand."""
    duration, n = str(entry.get("duration") or ""), int(entry.get("full_ticks") or 0)
    if duration == se.TICKS:
        return str(n) if n else se.BY_HAND
    return duration if duration in se.PICKED else se.BY_HAND


def aftermaths(session):
    ch = session.character
    here = [(s.sid, s.name) for s in (ch.statuses if ch else ())]
    have = {n for _i, n in here}
    return tuple(here + [(e["id"], e["name"]) for e in cs.load_shipped(sw.KIND).entries if e["name"] not in have])


def own_ref(ch, name):
    """The source ref of a new own status: "own", numbered when an own one of that name is on the sheet already (it is
    another status, not the old one switched on again)."""
    have = [s.source for s in ch.statuses if s.name == name and s.source.partition(":")[0] == sk.OWN]
    return sk.OWN if not have else "%s:%d" % (sk.OWN, len(have) + 1)


def effect(form):
    """The data of one effect row {target, value, btype}; raises EffectFormError."""
    return ef.to_data(ef.build(dict({"mode": "add", "condition": "", "scope": "", "situational": ""}, **form)))


def effect_text(tr, session, data):
    from wp.app import effect_text as et
    from wp.catalog import convert
    return et.effect(tr, session.character, convert.effect(data))


def own_entry(name, effects=(), text="", basic=False, aftermath="", ask=False):
    out = {"name": str(name).strip(), "effects": list(effects), "text": str(text or "").strip(),
           "source_kind": sk.BASIC if basic else sk.OWN}
    if aftermath:
        out.update(aftermath=aftermath, aftermath_ask=bool(ask))
    return out
