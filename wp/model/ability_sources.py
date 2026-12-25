"""Package 62 (owner 2026-12-14): the Sources of one ability score (the number "ability:<id>" of the Sources window,
read-only like "skill:<name>") and the stats line / the Abilities tab data.

The score shown is the CURRENT value: base + race + the stored bonuses + the effects aimed at "stat:<id>" (typed
stacking, sheet_targets.value) - the damage - the drain (Ability.permanent; RULES/stats.md). One row per part, named
(D-SRC: the item, status, feat ... that gives it); the rows add up to derived_view.ability_current.

mark(ch, name): "bad" when anything lowers the score (damage, drain, a negative bonus or effect), "good" when it has
only bonuses (a positive stored bonus or effect), "" otherwise. The race part counts as the base (not a bonus).
A view never raises (GOTCHAS): an unknown ability gives no rows.
"""
from wp.core import bonuses as bo
from wp.model import blocks as blk
from wp.model import derived_view as dv
from wp.model import sheet_targets as stg

PREFIX = "ability:"
RULE_FILE = "stats.md"
GOOD, BAD = "good", "bad"


def known(ch, number):
    return number.startswith(PREFIX) and number[len(PREFIX):] in ch.abilities


def effect_bonuses(ch, name):
    """The effects aimed at stat:<name> (the same list sheet_targets.value stacks; the stored scores context)."""
    target = stg.STAT + name
    if not stg._has(ch, target):
        return []
    bs = [b for b in stg.sheet_bonuses(ch, stg.base_context(ch))
          if b.target == target and b.btype not in bo.AC_ONLY_TYPES and not b.cells]
    return blk.unblocked(ch, bs, target)


def view(ch, name):
    """(total, rows) of the ability `name`."""
    from wp.model import sources as src
    if name not in ch.abilities:
        return 0, []
    ab = ch.ability(name)
    rows = [src.stored_row("ability_base", ab.base)]
    if ab.race:
        rows.append(src.stored_row("ability_race", ab.race))
    for s, v in ab.bonuses:
        rows.append(src._row("stored:" + str(s), src.source_name(ch, s), src.STORED, v,
                             record=src._record_kind(ch, s)))
    rows += src.effect_rows(ch, effect_bonuses(ch, name))
    if ab.damage:
        rows.append(src.stored_row("ability_damage", -ab.damage))
    if ab.permanent:
        rows.append(src.stored_row("ability_drain", -ab.permanent))
    fixed = stg.stat_set(ch, name)
    if fixed is not None:                  # package 74: a status that sets the score ("effective Dexterity 0")
        rows = [r for r in rows if r["value"] or r["id"] not in _setters(ch, name)]
        rows.append(src._row(fixed[0], src.source_name(ch, fixed[0]), src.EFFECT, _set_change(ch, name),
                             record=src._record_kind(ch, fixed[0])))
    most = stg.limit(ch, name)
    over = sum(r["value"] for r in rows if r["counted"]) - dv.ability_current(ch, name)
    if most is not None and over > 0:      # package 87C G4: "the sum 15, the limit 12"
        rows.append(dict(src._row(most[0], src.source_name(ch, most[0]), src.EFFECT, -over, record=src._record_kind(ch, most[0])),
                         limit=(over + most[1], most[1])))
    return dv.ability_current(ch, name), rows


def _setters(ch, name):
    """The sources whose effect sets this score: the ids and the names (a status bonus carries its name)."""
    from wp.model import sources as src
    ids = [s for s, e in blk.active_effects(ch) if e.target == stg.STAT + name and e.sets_stat()]
    return set(ids) | {src.source_name(ch, s) for s in ids}


def _set_change(ch, name):
    """What the setting effect did to the score: the score it says minus the score without it."""
    fixed = stg.stat_set(ch, name)
    return 0 if fixed is None else fixed[1] - ch.ability(name).current - stg.value(ch, stg.STAT + name)


RACE_RECORD = "race"                   # an effect of a race ability counts as the race part (Q443)


def _parts(ch, name):
    """(race part of the effects and stored bonuses, the other bonus values that count)."""
    from wp.model import sources as src
    ab = ch.ability(name)
    race, other = 0, []
    for s, v in ab.bonuses:
        if src._record_kind(ch, s) == RACE_RECORD:
            race += v
        else:
            other.append(v)
    for r in src.effect_rows(ch, effect_bonuses(ch, name)):
        if not r["counted"]:
            continue
        if r.get("record") == RACE_RECORD:
            race += r["value"]
        else:
            other.append(r["value"])
    if stg.stat_set(ch, name) is not None:
        other.append(_set_change(ch, name))
    return race, other


def race_part(ch, name):
    """The whole race bonus of a score: the stored race field and what the race abilities add (Q443). The price of
    a bought +1 counts base + this (RULES/training.md "Ability score cost")."""
    return ch.ability(name).race + _parts(ch, name)[0]


def mark(ch, name):
    """bad: damage, drain or a penalty (not of the race); good: only bonuses; "" otherwise (Q443: race = base)."""
    if name not in ch.abilities:
        return ""
    ab = ch.ability(name)
    _race, values = _parts(ch, name)
    if ab.damage > 0 or ab.permanent > 0 or any(v < 0 for v in values):
        return BAD
    return GOOD if any(v > 0 for v in values) else ""


def table(ch):
    """{ability: {current, mod, base, race, bonuses, damage, drain, mark}} (the stats line and the Abilities tab);
    base + race + bonuses - damage - drain = current."""
    out = {}
    for a in ch.abilities:
        ab = ch.ability(a)
        cur = dv.ability_current(ch, a)
        race = ab.race + _parts(ch, a)[0]
        bonus = cur - ab.base - race + ab.damage + ab.permanent      # the other stored bonuses and effects
        out[a] = {"current": int(cur), "mod": int(dv.ability_mod(ch, a)), "base": int(ab.base), "race": int(race),
                  "bonuses": int(bonus), "damage": int(ab.damage), "drain": int(ab.permanent), "mark": mark(ch, a),
                  "drain_notes": tuple(ab.drain_notes)}
    return out
