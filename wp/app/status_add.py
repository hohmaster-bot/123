"""The data of the dialog "+ Status" (package 72 C, owner 2026-12-17; RULES/buffs.md "How a status starts"). Qt-free.

PAGES: basic (the basic conditions), catalog (every other shipped status), spells (the statuses of the spells and powers
of the catalog, a spell without a status block as a plain one), own (the player's catalog), new (make one here).
rows(session, page, text) -> ((key, name, hover text, entry, source), ...) filtered by the typed text, at most LIMIT; on
    the page "spells" the character's own spells come first (package 75): the key "known:<spell id>:<row>".
spell_of(session, key) -> the Known / unknown spell a status comes from: {name, spid, circle, on_self} for a cast
    (run_action.cast), or None: "Cast" pays the cost and starts it, "Effect only" (start) starts it free.
start(session, key, entry, source, how) -> (command, parameters) of "Effect only".
own_entry(...) -> the catalog-like entry of a status made in the dialog; its effects are checked by the effect form of
    the effect editor (EffectFormError), so a broken formula never reaches the sheet.
own_ref(ch, name) -> its source ref.
aftermaths(session) -> ((status id, name), ...): what can start when the new one ends (package 56).
"""
from wp.app import spell_data as sd
from wp.app import spell_self
from wp.app import status_end as se
from wp.app import status_names
from wp.app import status_window as sw
from wp.app import ui_data
from wp.catalog import store as cs
from wp.model import effect_form as ef
from wp.model.effect_form import EffectFormError  # noqa: F401 (the dialog catches it)
from wp.model import spell_blocks
from wp.model import status_kinds as sk

BASIC, CATALOG, SPELLS, OWN, NEW = "basic", "catalog", "spells", "own", "new"
PAGES = (BASIC, CATALOG, SPELLS, OWN, NEW)
KNOWN = "known:"                       # the key of a status of a spell the character knows
LIMIT = 200                            # rows of one page (the spell catalog has thousands: the search narrows them)


def _fits(e, text):
    t = str(text or "").strip().lower()
    return not t or t in str(e.get("name", "")).lower() or t in str(e.get("name_en", "")).lower()


def _page_of(e, shipped):
    k = sk.entry_kind(e, shipped)
    return k if k in (sk.BASIC, sk.OWN) else CATALOG


def _own_rows(session, text):
    """The statuses of the spells the character knows: their effects and rounds now (package 75)."""
    from wp.commands import status_cmds as sc
    limit, out = sd.until_ended_over(session), []
    for sp in sorted(session.character.spells, key=lambda s: (s.circle, s.name)):
        for (i, _name, _kind, n, _f, _dc, _t), row in zip(sd.status_rows(session, sp), spell_blocks.of(sp)):
            e = sc.row_entry(sp, row, i)
            if _fits({"name": sp.name, "name_en": e["name"]}, text):
                if n is not None and 0 < n <= limit:
                    e = dict(e, duration=se.TICKS, full_ticks=n)
                out.append((KNOWN + "%s:%d" % (sp.spid, i), "%s (%s)" % (e["name"], sp.name), sp.name, e, "spell:" + sp.spid))
    return out


def hover(tr, session, row):
    """The line under the list: the spell or the text of the status and what its effects do."""
    _key, _name, head, entry, _source = row
    parts = [head, ", ".join(effect_text(tr, session, d) for d in entry.get("effects") or ())]
    if status_names.what(entry):                 # package 102, B5: what it changes, not "a status of the spell"
        return status_names.what(entry)
    text = str(entry.get("text") or "")
    return ". ".join(p.rstrip(".") for p in parts + [text if text and text not in head else ""] if p)


def spell_of(session, key):
    head, _sep, rest = key.partition(":")
    if head + ":" == KNOWN:
        spid, _sep, i = rest.rpartition(":")
        sp = next(s for s in session.character.spells if s.spid == spid)
        return {"name": sp.name, "spid": spid, "circle": sp.circle, "on_self": (int(i),)}
    if key.startswith("spellcat_"):
        eid = key[len("spellcat_"):]
        for e in (ui_data.catalog_entry(session, "spells", x) for x in (eid, eid.rpartition("_")[0]) if x):
            got = next((g for g in spell_self.statuses(e) if g[0]["id"] == key), None) if e else None
            if got:
                return _unknown(e, *got)
        return None
    if head != "catalog":
        return None
    if not _made_for_spell(session, rest):
        return None
    for sp in session.character.spells:              # a status of the catalog a spell names
        i = next((i for i, row in enumerate(spell_blocks.of(sp)) if row.status == rest), None)
        if i is not None:
            return {"name": sp.name, "spid": sp.spid, "circle": sp.circle, "on_self": (i,)}
    for e, _layer in cs.merged(session.catalog("spells")):
        i = next((i for i, d in enumerate(e.get("status_block") or ()) if d.get("status") == rest), None)
        if i is not None:
            return _unknown(e, *spell_self.statuses(e)[i])
    return None


def _made_for_spell(session, sid):
    """A basic condition belongs to nobody (Q512 closed: no automatic link)."""
    return (ui_data.catalog_entry(session, sw.KIND, sid) or {}).get("source_kind") == "spell"


def _unknown(e, entry, source):
    return {"name": str(e["name"]), "spid": "", "circle": int(e.get("circle") or 0),
            "on_self": ({"entry": entry, "source": source},)}


def start(session, key, entry, source, how, cid=""):
    if cid:                                # package 89A: on a creature
        return "creature_apply_status", dict(how, cid=cid, entry=entry, source=source)
    if key.startswith(KNOWN):
        got = spell_of(session, key)
        return "spell_status", dict(how, spid=got["spid"], index=got["on_self"][0])
    return "apply_status", dict(how, entry=entry, source=source)


def rows(session, page, text=""):
    if page == NEW or session.character is None:
        return ()
    if page == SPELLS:
        out = _own_rows(session, text)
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
            out.append(("catalog:" + e["id"], status_names.shown(e), status_names.what(e) or str(e.get("text") or e.get("description") or ""), e, ""))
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
