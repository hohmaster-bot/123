"""Package 53: what the Spells tab needs (D25: wp/ui reads only wp/app). Qt-free; no spell rule is computed here: the
prices come from the commands' own price functions, the cast numbers from a dry run of cast_spell (ui_data.cast_offer).

- known_rows(session): the character's spells (spid, name, circle, school, record);
- catalog_rows(session): the spell catalog entries (eid, name, circle, school, entry, taken);
- filtered(rows, circle, school, text): the rows that pass the filters (circle None / school "" = any);
- schools(rows): the school names for the filter (the main word, "evocation (fire)" -> "evocation");
- card(spell or entry): ((field, text), ...) of the spell card shown on hover (empty fields left out);
- circle_offer(session, circle): the cast numbers of a circle (cached per call by the caller);
- new_price(session, circle): the training price of a new spell (learn_spell / catalog Buy);
- upgrade_preview(session, spid, name, metamagic): {price, used, need, max, after, taken} before a spell upgrade.
"""
from wp.app import ui_data

CARD = ("school", "levels", "casting_time", "components", "range", "target", "area", "duration", "save", "sr", "book")
KNOWN, ALL = "known", "all"
NAME = 1                               # the row fields: (id, name, circle, school, record ...)
CIRCLE = 2
SCHOOL = 3
MODES = (KNOWN, ALL)


def known_rows(session):
    ch = session.character
    return [(s.spid, s.name, int(s.circle), s.school, s) for s in sorted(ch.spells, key=lambda s: (s.circle, s.name))]


def catalog_rows(session):
    from wp.catalog import store as cs
    ch = session.character
    taken = {s.source[len("catalog:"):] for s in ch.spells if s.source.startswith("catalog:")}
    out = []
    for e, _layer in cs.merged(session.catalog("spells")):
        try:
            circle = int(e.get("circle", 0))
        except (TypeError, ValueError):
            continue
        out.append((e["id"], e.get("name", e["id"]), circle, str(e.get("school", "") or ""), e, e["id"] in taken))
    return sorted(out, key=lambda r: (r[CIRCLE], r[NAME].lower()))


def school_word(school):
    return (school or "").split("(")[0].strip().lower()


def schools(rows):
    return sorted({school_word(r[SCHOOL]) for r in rows if school_word(r[SCHOOL])})


def filtered(rows, circle=None, school="", text=""):
    t = (text or "").strip().lower()
    return [r for r in rows if (circle is None or r[CIRCLE] == int(circle))
            and (not school or school_word(r[SCHOOL]) == school) and (not t or t in r[NAME].lower())]


def card(rec):
    """((field, text), ...): the spell card fields of a Spell record or a catalog entry dict that are not empty."""
    get = rec.get if isinstance(rec, dict) else (lambda k, d="": getattr(rec, k, d))
    return tuple((k, str(get(k, "") or "")) for k in CARD if str(get(k, "") or "").strip())


def description(rec):
    return str(rec.get("description", "") if isinstance(rec, dict) else rec.text)


def circle_offer(session, circle):
    return ui_data.cast_offer(session, circle=int(circle))


def new_price(session, circle):
    from wp.commands.spell_cmds import new_spell_price
    from wp.rules_data import rules as rd
    ch = session.character
    with rd.using(ch):
        return new_spell_price(ch, int(circle))


def upgrade_preview(session, spid, name="", metamagic=0):
    """The numbers of one spell upgrade before buying (the command keeps every rule): price, slots used / needed /
    max / after, the taken upgrades ((name, slots), ...); None when the spell is gone."""
    from wp.commands import spell_cmds as sc
    from wp.core import training as tr
    sp = next((s for s in session.character.spells if s.spid == spid), None)
    if sp is None:
        return None
    used = sc.slots_used(sp)
    need = sc.upgrade_slots(sp, name, max(0, int(metamagic or 0)))
    return {"price": tr.mastery_cost(sp.circle), "used": used, "need": need, "max": int(tr.MASTERY_SLOTS),
            "after": used + need, "taken": tuple((u.name, int(u.slots)) for u in sp.upgrades)}
