"""The class of the character (package 45, RULES/classes.md; owner D-C1, D-C2). Computed on read (D6).

view(ch): the class entry the character took (name, hit die, professionalism text and count; package 46, owner
Q337: no class skills, proficiency or skill points), its abilities (the feats with the source class:<id>, in the order taken, with their class level and choice
group), the formula numbers of those abilities (computed on the current sheet: level, stat modifiers, overload,
professionalism, pool:<id> ...; a broken formula reads 0) and the warnings.
warnings(ch): the app WARNS and never blocks (the GM polices it). Tuples of ids and numbers (journal safe):
Package 46 (owner Q342 "rezh'"): an option is cut into single abilities (field option): a group counts OPTIONS, an option
counts as taken when any of its abilities is taken.
- ("group_over", group, taken, allowed): more options of a choice group than its pick hint allows at this level;
- ("option_over", ability id, taken, allowed): package 89B: a repeatable option taken more often than its limit;
- ("group_left", group, taken, allowed): fewer taken than allowed (a hint: N more may be picked);
- ("below_level", ability id, min level, level): an option whose minimum level is above the character level;
- ("needs", ability id, needed ability id): a prerequisite ability is not taken;
- ("excludes", ability id, other ability id): an ability that takes the other away is held with it;
- ("choice_needed", ability id, kind): package 48: an ability whose target the player has not chosen yet (the
  familiar skill); its "@choice" effects count for nothing until set_ability_choice.
A repeatable option (Izuchenie magii, Zona pomeh) taken again gets the id <id>_2, <id>_3 ...: every copy counts in its
group; its needs / excludes compare the catalog ids (the copy suffix dropped).
The class level is the character level (one class, no multiclass).
"""
import functools

from wp.catalog import class_catalog as ccat
from wp.core import formula as fm
from wp.model import classes as klass


def class_feats(ch):
    return tuple(f for f in ch.feats if f.source.startswith(ccat.SOURCE))


def _value(ch, formula):
    from wp.model import derived_view as dv
    try:
        return fm.evaluate(str(formula), dv.context(ch))
    except (fm.FormulaError, TypeError, ValueError):
        return 0


def formula_value(ch, formula):
    """A formula on the current sheet (a broken one reads 0)."""
    return _value(ch, formula)


def allowed(ch, pick):
    """The pick hint of a group at the character level ("" = no limit: None)."""
    return _value(ch, pick) if str(pick).strip() else None


def groups(ch):
    """{group: (taken, allowed)} of the class choice groups the character has options of (an option counts once;
    a repeated copy <id>_<n> of an ability without an option counts as one more option; package 89B: an option takes its
    points of the group, 1 unless the text gives it a price)."""
    out = {}
    for f in class_feats(ch):
        if f.group:
            taken, pick = out.get(f.group, ({}, f.pick))
            taken[f.option or f.fid] = int(f.points)
            out[f.group] = (taken, pick or f.pick)
    return {g: (sum(n.values()), allowed(ch, p)) for g, (n, p) in out.items()}


def times(ch):
    """{ability id: (how many copies are taken, how many the level allows)} of the abilities with a limit (package 89B)."""
    out = {}
    for f in class_feats(ch):
        if f.limit:
            out[base_id(f)] = (out.get(base_id(f), (0, 0))[0] + 1, _value(ch, f.limit))
    return out


def warnings(ch):
    out = []
    for g, (taken, cap) in sorted(groups(ch).items()):
        if cap is None:
            continue
        if taken > cap:
            out.append(("group_over", g, taken, cap))
        elif taken < cap:
            out.append(("group_left", g, taken, cap))
    out += [("option_over", fid, n, top) for fid, (n, top) in sorted(times(ch).items()) if n > top]
    have = {f.fid for f in ch.feats} | {base_id(f) for f in ch.feats}
    from wp.model import classes as klass
    out += klass.low_stat(ch)                          # package 93: the stat the spells of the table need
    for f in class_feats(ch):
        if f.min_level and f.min_level > ch.level:
            out.append(("below_level", f.fid, f.min_level, ch.level))
        if f.needs and f.needs not in have:
            out.append(("needs", f.fid, f.needs))
        for x in f.excludes:
            if x in have:
                out.append(("excludes", f.fid, x))
    from wp.model import ability_choice as ach
    out += [("choice_needed", fid, kind) for fid, kind in ach.missing(ch)]
    if ch.professionalism > ch.level:        # package 49: professionalism by number warns above the level
        out.append(("prof_over_level", ch.professionalism, ch.level))
    return tuple(out)


@functools.lru_cache(maxsize=1)
def _entries():
    from wp.catalog import store
    return frozenset(e["id"] for e in store.load_shipped("class_abilities").entries)


def base_id(f):
    """The catalog id of a class ability (a repeated copy <id>_<n> -> <id>). Package 94B: "<id>_2" may be an entry of its own (42 of the
    wizard are): the catalog says."""
    if f.fid in _entries():
        return f.fid
    head, _, tail = f.fid.rpartition("_")
    return head if f.source.startswith(ccat.SOURCE) and tail.isdigit() and head else f.fid


def numbers(ch):
    """((ability id, number id, name, value, formula, note), ...) of the class abilities, in the order taken."""
    from wp.model.ability_choice import NOT_CHOSEN, PLACEHOLDER
    return tuple((f.fid, n.nid, n.name.replace(PLACEHOLDER, f.choice or NOT_CHOSEN), _value(ch, n.formula), n.formula, n.note)
                 for f in class_feats(ch) for n in f.numbers)


SPELL_DC_BASE = "spell_dc_base"         # the class number "KS zaklinanij bez kruga (+ krug zaklinaniya)"
SPELL_DC_MORE = ("passion", "echo_dc")  # package 90: numbers an ability adds to it while its pool is not empty


def spell_dc(ch, circle):
    """Package 51: the spell save DC of a circle = the class number spell_dc_base + the circle (the class texts:
    "10 + krug zaklinaniya + modifikator"); None when the class has no such number. Package 90: with the numbers
    that raise it (the passion of the pyromancy, the echo of the exomancy)."""
    have = [(nid, v) for _f, nid, _n, v, _fo, _no in numbers(ch)]
    base = next((v for nid, v in have if nid == SPELL_DC_BASE), None)
    more = sum(int(v or 0) for nid, v in have if nid in SPELL_DC_MORE)
    return None if base is None else int(base) + int(circle) + more


SPELL_HIT_MORE = ("passion",)           # package 90: numbers an ability adds to the attacks with a spell


def spell_hit(ch):
    """((the name of the ability, value), ...): what the class adds to the roll to hit of a spell."""
    names = {f.fid: f.title or f.fid for f in class_feats(ch)}
    return tuple((names[fid], int(v)) for fid, nid, _n, v, _fo, _no in numbers(ch) if nid in SPELL_HIT_MORE and v)


def cantrips(ch):
    """Package 51: (current, max) of the class cantrip charges (ClassInfo.cantrip_charge), or None."""
    from wp.model import usage as us
    ci = klass.info(ch)
    ref = ci.cantrip_charge if ci is not None else ""
    f = next((x for x in ch.feats if ref.startswith("feat:") and x.fid == ref[len("feat:"):]), None)
    return us.charges("feat", f) if f is not None else None


def view(ch):
    ci = klass.info(ch)
    head = {} if ci is None else {"id": ci.cid, "name": ci.name, "hit_die": ci.hit_die,
                                  "professionalism_text": ci.professionalism_text,
                                  "typed_numbers": ci.typed_numbers, "spellbook": ci.spellbook,
                                  "bab": ci.bab, "fort": ci.fort, "ref": ci.ref, "will": ci.will,   # package 51 (Q380)
                                  "caster": ci.caster, "mana": ci.mana, "cantrip_charge": ci.cantrip_charge}
    return {"class": head, "professionalism": int(ch.professionalism),
            "abilities": tuple((f.fid, f.title, f.class_level, f.group, f.text, f.option) for f in class_feats(ch)),
            "choices": tuple((f.fid, f.choice_kind, f.choice) for f in class_feats(ch) if f.choice_kind),
            "groups": groups(ch), "numbers": numbers(ch), "warnings": warnings(ch)}
