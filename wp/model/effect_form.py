"""The effect editor form, Qt-free (package 38 P5, owner decision 9; ARCH decision D37; closes Q276).

targets() -> every effect target an editor offers: the roll and defence targets of the core, the sheet targets
    (wp/catalog/data/sheet_targets.json; a prefix target ends with ':' and takes an id) and const:<id> of every
    numeric rule constant (the view effect_targets).
search(text) -> the targets containing the text (case-insensitive).
build(form, old) -> Effect from a form {target, value, mode, condition, scope, situational, btype}, or EffectFormError
    (reason, values): a target outside the list, an empty value, a broken formula (the formula checker), "replace" on
    a target that is neither a rule constant nor a stat score, an unknown condition kind, a scope where the target has none, an unknown
    bonus type. Invalid input never becomes an effect.
form_of(effect) -> the form of an existing effect (the editor fills its fields); to_data(effect) -> the catalog form
    of an effect (only the fields that differ from the defaults).
"""
from dataclasses import replace

from wp.core import bonuses as bo
from wp.core import dice as dc
from wp.core import formula as fm
from wp.core.effects import TEMP_HP, Effect

CONST, STAT = "const:", "stat:"
DAMAGE_PART = "damage_part:"           # package 73: one more part of the weapon damage (wp/model/damage_parts.py)
DR = "dr"                              # package 74: its value may carry the bypass: "5/drobyashchee"
REPLACE = "replace"
MODES = ("add", REPLACE)
SCOPES = ("", "melee", "ranged", "natural", "melee_natural")
SCOPED_TARGETS = ("damage_per_pain", "weapon_die_step")          # Effect.scope exists only there (package 37, Q279)
CORE_TARGETS = (bo.AC, bo.ATTACK, bo.DAMAGE, bo.SAVE, bo.SAVE_PREFIX + "fort", bo.SAVE_PREFIX + "ref",
                bo.SAVE_PREFIX + "will", bo.SKILL, bo.SKILL_PREFIX, bo.INITIATIVE, bo.CMB, bo.MANEUVER, bo.CMD,
                bo.ROLLS, bo.SPEED, bo.CRIT_RANGE, bo.LUCKY)
PLAIN_CONDITIONS = ("hp_full", "bp_full", "in_combat", "can_be_flanked", "can_be_surprised", "still", "first_attack")
NUMBER_CONDITIONS = ("pressure_eq:", "pressure_ge:", "pressure_le:", "pain_ge:", "moved_ge:")
ID_CONDITIONS = ("pool_ge:", "charges_left:", "status_tag:", "manual:", "stance:", "wears_le:")
FIELDS = ("target", "value", "mode", "condition", "scope", "situational", "btype", "stacks")


DAMAGE_TAKEN = "damage_taken"


class EffectFormError(ValueError):
    def __init__(self, reason, values=()):
        super().__init__(reason)
        self.reason, self.values = reason, tuple(values)


def targets():
    from wp.model import defense_view as dfv
    from wp.model import sheet_targets as stg
    from wp.rules_data import rules as rd
    sheet = tuple(t for t in stg.TARGETS if t != CONST)
    consts = tuple(CONST + cid for cid in sorted(rd.numeric_ids()))
    parts = tuple(DAMAGE_PART + t for t in dfv.TYPES)      # package 73: every damage type by its name
    return tuple(sorted(set(CORE_TARGETS + sheet + parts))) + consts


def search(text):
    t = str(text or "").strip().lower()
    return tuple(x for x in targets() if t in x.lower())


def target_ok(target, offered=None):
    offered = targets() if offered is None else offered
    if target in offered and not target.endswith(":"):
        return True
    if target.startswith(CONST):
        return False                               # a rule constant must be one of the listed ids
    return any(p.endswith(":") and target.startswith(p) and len(target) > len(p) for p in offered)


def condition_ok(cid):
    if not cid:
        return True
    for part in cid.split("&"):
        if part in PLAIN_CONDITIONS:
            continue
        num = next((p for p in NUMBER_CONDITIONS if part.startswith(p)), None)
        if num is not None:
            rest = part[len(num):]
            if rest.lstrip("-").isdigit():
                continue
            return False
        idp = next((p for p in ID_CONDITIONS if part.startswith(p)), None)
        if idp is None or not part[len(idp):].strip():
            return False
    return True


def _value(text):
    v = str(text if text is not None else "").strip()
    if not v:
        raise EffectFormError("effect_value_needed")
    if v.lstrip("-").isdigit():
        return int(v)
    try:
        fm.validate(v)
    except fm.FormulaError as e:
        raise EffectFormError("bad_effect_formula", (v, str(e)))
    return v


def _dice(target, text):
    """Package 73: "1d6" / "1d6+2" as the value of a damage target: (the dice, the flat part), else None."""
    if not (target in (bo.DAMAGE, TEMP_HP) or target.startswith(DAMAGE_PART)):
        return None
    dice, rest = dc.split(str(text or ""))             # queue task 40: the rest may be a formula ("1d10 + level")
    if not dice or not dc.valid(dice):
        return None
    d = dc.parse(dice)
    return "%dd%d" % (d.count, d.size), _value(rest)


def _dr(target, text):
    """Package 74 (Q504): a DR written with what goes through it, "5/drobyashchee": (the number, the bypass text)."""
    head, sep, tail = str(text or "").partition("/")
    return (head.strip(), tail.strip()) if target == DR and sep and head.strip().isdigit() else None


def build(form, old=None):
    """old: the effect that is changed: what the form does not show (its weapon, its free note, its blocks) stays."""
    f = dict(form or {})
    target = str(f.get("target", "")).strip()
    if not target_ok(target):
        raise EffectFormError("unknown_effect_target", (target,))
    dice, dr = _dice(target, f.get("value")), _dr(target, f.get("value"))
    value = dice[1] if dice else _value(dr[0] if dr else f.get("value"))
    if target == DAMAGE_TAKEN and isinstance(value, int) and value < 0:     # package 81: less damage is DR
        raise EffectFormError("damage_taken_positive")
    mode = f.get("mode") or "add"
    if mode not in MODES:
        raise EffectFormError("unknown_effect_mode", (mode,))
    if mode == REPLACE and not target.startswith((CONST, STAT)) and target != "spell_resistance":  # pkg 74, 85
        raise EffectFormError("replace_const_only", (target,))
    cond = str(f.get("condition", "") or "").strip()
    if not condition_ok(cond):
        raise EffectFormError("unknown_condition", (cond,))
    scope = f.get("scope", "") or ""
    if scope not in SCOPES or (scope and target not in SCOPED_TARGETS):
        raise EffectFormError("scope_not_allowed", (scope, target))
    btype = f.get("btype", "") or bo.FLAT
    if btype not in bo.TYPES:
        raise EffectFormError("unknown_bonus_type", (btype,))
    keep = old is not None and old.target == target
    base = old if keep else Effect(target)
    note = REPLACE if mode == REPLACE else base.note if base.note != REPLACE else ""
    if target == DR:
        note = dr[1] if dr else ""
    return replace(base, value=value, btype=btype, note=note, condition=cond, dice=dice[0] if dice else "",
                   situational=str(f.get("situational", "") or "").strip(), scope=scope,
                   stacks=bool(f.get("stacks", base.stacks)) if target in (DR, TEMP_HP) else base.stacks)


def form_of(e):
    value = str(e.value)
    if e.dice and dc.valid(e.dice):        # package 73: "1d6" and "1d6+2" are written as one value
        value = e.dice + (("%+d" % e.value if e.value else "") if isinstance(e.value, int) else " + " + str(e.value))
    if e.target == DR and e.note and value.isdigit():
        value += "/" + e.note
    return {"target": e.target, "value": value, "mode": REPLACE if e.note == REPLACE else "add",
            "condition": e.condition, "scope": e.scope, "situational": e.situational, "btype": e.btype,
            "stacks": e.stacks}


def to_data(e):
    """The catalog form of an effect: the fields that differ from the defaults."""
    import dataclasses
    base = Effect(e.target)
    out = {"target": e.target}
    for fld in dataclasses.fields(e):
        v = getattr(e, fld.name)
        if fld.name != "target" and v != getattr(base, fld.name):
            out[fld.name] = list(v) if isinstance(v, tuple) else v
    return out
