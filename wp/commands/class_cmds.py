"""Class commands (package 25 B, model/classes.py): set_class(class_id, catalog) takes a snapshot of the catalog entry
(catalog kind "classes"; catalog = a loaded catalog or its merged layers, None = the shipped file); "" removes the
class (everything typed by hand as before). set_bab_override / set_save_override: hand values that win over the class
(value None clears it).
set_class_numbers(bab, fort, ref, will, caster, mana): package 51 (owner Q380): the numbers of the class record the
player types (D-C1); None = unchanged; refused without a class. set_class of the SAME class keeps them.
set_ability_choice(fid, value): package 48 (Q354 was a bug): the pick of an ability that asks a choice (Feat.choice_kind,
e.g. the skill of Kompetenciya famil'yara); a skill must be one of the character's skills; "" clears the pick.
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core.frozen import FrozenDict
from wp.model import classes as klass
from wp.model import derived_view as dv
from wp.model.class_types import GOOD, MEDIUM, POOR, SAVES, ClassInfo

GROWTHS = (GOOD, MEDIUM, POOR)
PROGRESSIONS = (GOOD, POOR)


def _entries(catalog):
    if catalog is None:
        from wp.catalog import store as cs
        catalog = cs.load_shipped("classes")
    if isinstance(catalog, dict):
        return dict(catalog)
    if hasattr(catalog, "entries"):
        return {e["id"]: e for e in catalog.entries}
    from wp.catalog import store as cs           # layers (shipped, user)
    return {e["id"]: e for e, _ in cs.merged(catalog)}


def class_info(entry):
    saves = {k: entry.get("saves", {}).get(k, POOR) for k in SAVES}
    if entry.get("bab_growth", MEDIUM) not in GROWTHS or any(v not in PROGRESSIONS for v in saves.values()):
        raise CommandError("bad class progression in %r" % entry.get("id"), "bad_class_progression",
                           values=(entry.get("id", ""),))
    return ClassInfo(cid=entry["id"], name=entry.get("name", ""), hit_die=int(entry.get("hit_die", 0)),
                     bab_growth=entry.get("bab_growth", MEDIUM), saves=saves,
                     spellbook=bool(entry.get("spellbook", False)),
                     divine=bool(entry.get("divine", False)),
                     spell_failure_mode=entry.get("spell_failure_mode", ""),
                     own_professionalism=bool(entry.get("own_professionalism", False)), notes=entry.get("notes", ""),
                     typed_numbers=bool(entry.get("typed_numbers", False)),
                     professionalism_text=str(entry.get("professionalism_text", "")),
                     module=str(entry.get("module", "")),
                     spells_known={str(k): tuple(int(x) for x in v)
                                   for k, v in dict(entry.get("spells_known", {})).items()},
                     circle_table=tuple(int(x) for x in entry.get("circle_table", ())),    # package 54
                     mana_table=() if entry.get("tables_by_ability") else tuple(int(x) for x in entry.get("mana_table", ())),
                     **{k: (str(entry[k]) if k in TEXT_NUMBERS else int(entry[k])) for k in CLASS_NUMBERS if k in entry})


CLASS_NUMBERS = ("bab", "fort", "ref", "will", "caster", "mana", "cantrip_charge", "caster_less")   # package 51 (Q380)
TEXT_NUMBERS = ("caster", "cantrip_charge")
TYPED = ("bab", "fort", "ref", "will", "caster", "mana")       # typed by the player (set_class_numbers)
NUMBERS = ("bab", "fort", "ref", "will")
MAGIC = ("progression", "progression_name", "progression_table", "progression_mana", "mana_mode",   # package 54
         "mana_progression", "mana_progression_name")                                                 # package 55
CASTERS = ("", "mana", "slots")             # "" / magic.MAGE / magic.SLOTS


def first_die(ch, new):
    """Package 77: level 1 = the maximum of the die (progression.md "Max HP"), so an untouched first roll follows the die of
    the class (d8 of a new character -> d4 of a wizard); a character at full HP stays at full HP. Rolls typed by hand stay."""
    old, die = klass.hit_die(ch), klass.hit_die(new)
    if old == die or not ch.hp_rolls or ch.hp_rolls[0] != old:
        return new
    full = ch.hp_current == dv.hp_max(ch)
    new = replace(new, hp_rolls=(die,) + tuple(ch.hp_rolls[1:]))
    top = dv.hp_max(new)
    return replace(new, hp_current=top if full else min(ch.hp_current, max(top, 0)) if ch.hp_current > 0 else ch.hp_current)


@command
def set_class(ch, class_id="", catalog=None):
    if not class_id:
        return commit(replace(ch, class_id="", class_info=None), "set_class", "no class")
    entries = _entries(catalog)
    if class_id not in entries:
        raise CommandError("no class %r" % (class_id,), "not_found", values=("classes", class_id))
    ci = class_info(entries[class_id])
    if ch.class_info is not None and ch.class_info.cid == class_id:      # package 51: the typed numbers are kept
        ci = replace(ci, **{k: getattr(ch.class_info, k) for k in TYPED + MAGIC})
        if ch.class_info.typed_numbers and any(getattr(ci, k) for k in NUMBERS):       # package 102, A3: a hero with typed numbers keeps them
            ci = replace(ci, typed_numbers=True)
    return commit(first_die(ch, replace(ch, class_id=class_id, class_info=ci)), "set_class", "class %s" % class_id)


@command
def set_class_numbers(ch, bab=None, fort=None, ref=None, will=None, caster=None, mana=None):
    """Package 51 (owner Q380): the class numbers the player types into the class record (Sources name the class). Package 102, A3: the
    numbers follow the level by themselves; a BAB or a save typed all the same makes them typed ones."""
    if not ch.class_id or ch.class_info is None:
        raise CommandError("no class: take a class first", "no_class")
    new = {}
    for key, v in (("bab", bab), ("fort", fort), ("ref", ref), ("will", will), ("mana", mana)):
        if v is not None:
            new[key] = int(v)
    if mana is not None and int(mana) < 0:
        raise CommandError("mana cannot be negative", "out_of_range", values=(mana, 0, None))
    if caster is not None:
        if str(caster) not in CASTERS:
            raise CommandError("caster must be one of %s" % (CASTERS,), "invalid_value", values=(caster,))
        new["caster"] = str(caster)
    if any(k in new for k in NUMBERS):
        new["typed_numbers"] = True
    ci = replace(ch.class_info, **new)
    return commit(replace(ch, class_info=ci), "set_class_numbers",
                  "class %s: " % ch.class_id + ", ".join("%s %s" % (k, v) for k, v in sorted(new.items())))


OWN_CLASS = "own_class"                    # package 54: the class id of a class made by hand on the Class tab


@command
def set_own_class(ch, name="", bab_growth="", saves=None):
    """Package 54 (owner: "v klasse nuzhno imet' vozmozhnost' bez kataloga nastroit' sebe togo zhe otstupnika"): a
    class record made by hand (typed numbers, no tables); its magic is set with set_class_magic. Package 102, A3 [OWNER]: the BAB and the
    saves are chosen, not typed: bab_growth good / medium / poor, saves {fort, ref, will: good / poor}; they follow the level."""
    name = str(name or "").strip()
    if not name:
        raise CommandError("the class needs a name", "empty_name")
    ci = ClassInfo(cid=OWN_CLASS, name=name, typed_numbers=True)
    if bab_growth or saves:
        rows = {k: dict(saves or {}).get(k, POOR) for k in SAVES}
        if (bab_growth or MEDIUM) not in GROWTHS or any(v not in PROGRESSIONS for v in rows.values()):
            raise CommandError("bad class progression", "bad_class_progression", values=(name,))
        ci = replace(ci, typed_numbers=False, bab_growth=bab_growth or MEDIUM, saves=rows)
    return commit(replace(ch, class_id=OWN_CLASS, class_info=ci), "set_own_class", "own class %s" % name)


def progressions(catalog=None):
    """((class id, name), ...) of the catalog classes that have a circle table (the progression picker)."""
    return tuple((cid, e.get("name", cid)) for cid, e in _entries(catalog).items() if e.get("circle_table"))


def mana_progressions(catalog=None):
    """Package 55: ((class id, name), ...) of the catalog classes that have a mana table (the mana picker)."""
    return tuple((cid, e.get("name", cid)) for cid, e in _entries(catalog).items() if e.get("mana_table"))


def _circle_row(table):
    from wp.core import magic as mg
    out = tuple(int(x) for x in table)
    if not out or any(x not in mg.CIRCLES for x in out):
        raise CommandError("circles must be 0..%d" % mg.CIRCLES[-1], "circle_out_of_range",
                           values=(mg.CIRCLES[-1],))
    return out


@command
def set_class_magic(ch, progression=None, circle_table=None, mana_mode=None, mana=None, catalog=None,
                    mana_progression=None):
    """Package 54: the class magic setup without the catalog. progression: "" = the class's own circle table,
    "<class id>" = that catalog class's table (copied: the file works without the catalog), "own" = the typed
    circle_table (one circle per level from level 1); mana_mode "table" / "manual" (mana = the typed number, its
    source "vruchnuyu"). None = unchanged. Refused without a class.
    Package 55 (owner, Q393 changed): the circle progression no longer brings a mana table. mana_progression =
    "<class id>": that catalog class's MANA table is copied (mana_mode "progression"); mana_mode "none" = no class
    mana. A class made by hand ("Svoj klass") has its mana by hand or none: table / progression are refused."""
    from wp.model import classes as klass
    if not ch.class_id or ch.class_info is None:
        raise CommandError("no class: take a class first", "no_class")
    ci, new = ch.class_info, {}
    if progression is not None:
        progression = str(progression)
        if progression in ("", ci.cid):
            new.update(progression="", progression_name="", progression_table=())
        elif progression == klass.OWN:
            table = ci.progression_table if circle_table is None else _circle_row(circle_table)
            new.update(progression=klass.OWN, progression_name="", progression_table=tuple(table))
        else:
            entries = _entries(catalog)
            e = entries.get(progression)
            if e is None or not e.get("circle_table"):
                raise CommandError("no class table %r" % (progression,), "not_found", values=("classes", progression))
            new.update(progression=progression, progression_name=e.get("name", progression),
                       progression_table=_circle_row(e["circle_table"]))
    elif circle_table is not None:
        if ci.progression != klass.OWN:
            raise CommandError("the circle table is typed only for the own progression", "invalid_value",
                               values=("circle_table",))
        new["progression_table"] = _circle_row(circle_table)
    if mana_progression is not None:
        e = _entries(catalog).get(str(mana_progression))
        if e is None or not e.get("mana_table"):
            raise CommandError("no class mana table %r" % (mana_progression,), "not_found",
                               values=("classes", mana_progression))
        new.update(mana_progression=str(mana_progression), mana_progression_name=e.get("name", mana_progression),
                   progression_mana=tuple(int(x) for x in e["mana_table"]))
        if mana_mode is None:
            mana_mode = klass.PROGRESSION
    if mana_mode is not None:
        if str(mana_mode) not in klass.MANA_MODES:
            raise CommandError("mana mode must be one of %s" % (klass.MANA_MODES,), "invalid_value",
                               values=(mana_mode,))
        if ch.class_id == OWN_CLASS and str(mana_mode) in (klass.TABLE, klass.PROGRESSION):
            raise CommandError("a class made by hand has its mana by hand or none", "own_class_mana",
                               values=(mana_mode,))
        if str(mana_mode) == klass.PROGRESSION and not new.get("progression_mana", ci.progression_mana):
            raise CommandError("choose the class whose mana table is used", "mana_progression_missing")
        new["mana_mode"] = str(mana_mode)
    if mana is not None:
        if int(mana) < 0:
            raise CommandError("mana cannot be negative", "out_of_range", values=(mana, 0, None))
        new["mana"] = int(mana)
    if not new:
        return commit(ch, "set_class_magic", "no change")
    return commit(replace(ch, class_info=replace(ci, **new)), "set_class_magic",
                  "class %s: " % ch.class_id + ", ".join("%s %s" % (k, v) for k, v in sorted(new.items())
                                                         if k not in ("progression_mana", "progression_table")))


@command
def set_bab_override(ch, value=None):
    return commit(replace(ch, bab_override=None if value is None else int(value)), "set_bab_override",
                  "bab override %s" % value)


@command
def set_save_override(ch, save="", value=None):
    if save not in SAVES:
        raise CommandError("save must be fort, ref or will", "unknown_save", values=(save,))
    over = {k: v for k, v in ch.save_override.items() if k != save}
    if value is not None:
        over[save] = int(value)
    return commit(replace(ch, save_override=FrozenDict(over)), "set_save_override", "save %s override %s" % (save, value))


def _word(feat, name, value):
    """Package 88: "Enemy" / "Enemy: Undead" with the choice of now."""
    head = feat.names_choice
    if name != head and not name.startswith(head + ": "):
        return name
    return "%s: %s" % (head, value) if value else head


def _named(feat):
    if not feat.names_choice:
        return feat
    return replace(feat, actives=tuple(replace(a, name=_word(feat, a.name, feat.choice)) for a in feat.actives))


@command
def set_ability_choice(ch, fid="", value=""):
    feat = next((f for f in ch.feats if f.fid == fid), None)
    if feat is None:
        raise CommandError("no feat %r" % (fid,), "not_found", values=("feats", fid))
    if not feat.choice_kind:
        raise CommandError("the ability %r asks no choice" % (fid,), "no_choice", values=(fid,))
    value = str(value or "")
    if value and feat.choice_kind == "skill":              # package 102, A5: any skill; one he does not have comes to the sheet
        from wp.commands.template_cmds import _with_skill
        ch = _with_skill(ch, value)
    from wp.model.character import ABILITIES
    if value and feat.choice_kind == "stat" and value not in ABILITIES:      # package 51 (G3)
        raise CommandError("no stat %r" % (value,), "not_found", values=("stats", value))
    if value and feat.choice_kind == "list" and not feat.choice_own and value not in feat.choice_options:      # package 87A2
        raise CommandError("no choice %r" % (value,), "not_found", values=("choice", value))
    if value and feat.choice_kind == "group":                          # queue task 65
        from wp.model import ability_choice as ach
        if value not in {v for v, _label in ach.options(ch, ach.GROUP)}:
            raise CommandError("no weapon group %r" % (value,), "not_found", values=("weapons", value))
    was = -1
    if value and feat.choice_kind == "weapon":                         # the weapon gets a row of its own at level 0
        from wp.commands.mastery_cmds import ensure_node
        from wp.model.mastery import named_id
        from wp.model import mastery as mst
        ch = ensure_node(ch, named_id(value))
        free = replace(ch, feats=tuple(replace(f, choice="") if f.fid == fid else f for f in ch.feats))
        was = mst.own_level(free, named_id(value))               # package 87C G5: the gift stands on this level
    feats = tuple(_named(replace(f, choice=value, choice_was=was)) if f.fid == fid else f for f in ch.feats)
    mine = {b.split(":", 1)[-1] for b in feat.brought if b.startswith("statuses:")} if feat.names_choice else ()
    ch = replace(ch, statuses=tuple(replace(s, name=_word(feat, s.name, value)) if s.sid in mine else s for s in ch.statuses))
    return commit(replace(ch, feats=feats), "set_ability_choice", "%s -> %s" % (fid, value or "-"))
