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
                     **{k: (str(entry[k]) if k in TEXT_NUMBERS else int(entry[k])) for k in CLASS_NUMBERS if k in entry})


CLASS_NUMBERS = ("bab", "fort", "ref", "will", "caster", "mana", "cantrip_charge")   # package 51 (Q380)
TEXT_NUMBERS = ("caster", "cantrip_charge")
TYPED = ("bab", "fort", "ref", "will", "caster", "mana")       # typed by the player (set_class_numbers)
CASTERS = ("", "mana", "slots")             # "" / magic.MAGE / magic.SLOTS


@command
def set_class(ch, class_id="", catalog=None):
    if not class_id:
        return commit(replace(ch, class_id="", class_info=None), "set_class", "no class")
    entries = _entries(catalog)
    if class_id not in entries:
        raise CommandError("no class %r" % (class_id,), "not_found", values=("classes", class_id))
    ci = class_info(entries[class_id])
    if ch.class_info is not None and ch.class_info.cid == class_id:      # package 51: the typed numbers are kept
        ci = replace(ci, **{k: getattr(ch.class_info, k) for k in TYPED})
    return commit(replace(ch, class_id=class_id, class_info=ci), "set_class", "class %s" % class_id)


@command
def set_class_numbers(ch, bab=None, fort=None, ref=None, will=None, caster=None, mana=None):
    """Package 51 (owner Q380): the class numbers the player types into the class record (Sources name the class)."""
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
    ci = replace(ch.class_info, **new)
    return commit(replace(ch, class_info=ci), "set_class_numbers",
                  "class %s: " % ch.class_id + ", ".join("%s %s" % (k, v) for k, v in sorted(new.items())))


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


@command
def set_ability_choice(ch, fid="", value=""):
    feat = next((f for f in ch.feats if f.fid == fid), None)
    if feat is None:
        raise CommandError("no feat %r" % (fid,), "not_found", values=("feats", fid))
    if not feat.choice_kind:
        raise CommandError("the ability %r asks no choice" % (fid,), "no_choice", values=(fid,))
    value = str(value or "")
    if value and feat.choice_kind == "skill" and not any(s.name == value for s in ch.skills):
        raise CommandError("no skill %r" % (value,), "not_found", values=("skills", value))
    from wp.model.character import ABILITIES
    if value and feat.choice_kind == "stat" and value not in ABILITIES:      # package 51 (G3)
        raise CommandError("no stat %r" % (value,), "not_found", values=("stats", value))
    feats = tuple(replace(f, choice=value) if f.fid == fid else f for f in ch.feats)
    return commit(replace(ch, feats=feats), "set_ability_choice", "%s -> %s" % (fid, value or "-"))
