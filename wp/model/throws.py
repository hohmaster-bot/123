"""A throw a class ability or a spell makes (package 87A2; RULES/combat.md "A throw of an ability or a spell"), read only.

The way of hitting is data: "ranged_touch", "melee_touch", "ranged", "melee" or "" (no roll to hit: the damage at once).
There is no weapon in it: the number to hit = BAB + the ability of the general attack number + size + pain + morale + what
acts on every attack; no enchantment, no mastery. The damage is a die roll too: pain and morale (model/spell_damage.py).
An ability says its damage in ClassActive.throw: {"hit", "count" (a formula of the dice), "die", "flat" (a formula),
"type" or "@choice", "range", "save", "dc" (a formula), "note"}."""
from wp.core import bonuses as bo
from wp.core import weapons as wpn
from wp.model import attack_view as av
from wp.model import blocks as blk
from wp.model import counted
from wp.model import derived_view as dv
from wp.model import iterative as itv
from wp.model import screen_view as scv
from wp.model import spell_damage as sd

RANGED_TOUCH, MELEE_TOUCH, RANGED, MELEE = "ranged_touch", "melee_touch", "ranged", "melee"
HITS = (RANGED_TOUCH, MELEE_TOUCH, RANGED, MELEE)
CHOICE = "@choice"


def kind(hit):
    """The general attack a way of hitting uses."""
    return scv.MELEE if hit in (MELEE_TOUCH, MELEE) else scv.RANGED


def is_attack(hit, counts=None):
    """The tag "attack" of an ability or a spell (package 87B, RULES/combat.md "Attack tag and iteration"): the player's
    word, else a roll to hit."""
    return bool(hit) if counts is None else bool(counts)


def penalty(ch, hit, counts=None):
    """The present place in the row of attacks, for what has the tag."""
    return itv.penalty(ch) if is_attack(hit, counts) else 0


def after(ch, hit, counts, info):
    """The character after a press with the tag: in combat the row goes on by one, however many rays there are."""
    if ch.in_combat and hit and not is_attack(hit, counts):       # package 95R: no place in the row of attacks, but a roll to hit
        return counted.after_attack(ch, None, free=True), info
    if not ch.in_combat or not is_attack(hit, counts):
        return ch, info
    from dataclasses import replace
    step = 0 if counted.holds_series(ch, None) else 1
    count = ch.iterative_count + step
    return replace(counted.after_attack(ch, None, hits=bool(hit)), iterative_count=count), dict(info, count=count, iterative=itv.penalty(ch))


def save_of(ch, a):
    """(the save, its DC) an ability asks for (ClassActive.throw: "save", "dc" = a formula); None = none."""
    from wp.model import class_view as cv
    t = a.throw
    return (str(t.get("save", "")), cv.formula_value(ch, t["dc"])) if t.get("dc") else None


def _bonuses(ch):
    """What acts on every attack, not on one weapon."""
    return tuple(dv.effect_bonuses(ch)) + tuple(av._item_bonuses(ch, None)) + tuple(av.proficiency_penalty(ch))


def to_hit(ch, hit, counts=None):
    """(the total, ((label, value, sources), ...))."""
    ch = counted.view(ch, None)
    which = kind(hit)
    source = scv.attack_source(ch, which)
    if source.startswith(scv.RECORD):          # a weapon stands behind the number of the sheet: not in this throw
        source = scv.DEFAULT_STAT[which]
    mods = sd.roll_modifiers(ch)
    lines = [("bab", scv.klass.bab(ch), ()), ("stat:" + source, dv.ability_mod(ch, source), ()),
             ("size", dv.size_mod(ch), ()), ("pain", mods["pain"], ()), ("morale", mods["morale"], ()),
             ("flat", scv._general(ch, which), ()), ("iterative", penalty(ch, hit, counts), ())]
    typed = av.typed_lines(blk.unblocked(ch, _bonuses(ch), bo.ATTACK), bo.ATTACK, frozenset())
    lines = [x for x in lines if x[1]] + [(x.label, x.value, x.sources) for x in typed if x.value]
    return sum(x[1] for x in lines), tuple(lines)


def lucky(ch):
    return wpn.lucky_threshold((), 0, av.lucky_extra(blk.unblocked(ch, _bonuses(ch), bo.LUCKY), frozenset()))


def damage(ch, flat, count):
    """(the flat part, its lines) of a damage of `count` dice: pain and morale belong to a roll of dice."""
    mods = sd.roll_modifiers(ch) if count else {"pain": 0, "morale": 0}
    lines = tuple((k, v, ()) for k, v in (("flat", int(flat)), ("pain", mods["pain"]), ("morale", mods["morale"])) if v)
    return sum(x[1] for x in lines), lines


def of_active(ch, a, choice="", asked=None):
    """((dice, flat, type), ...) of the damage of an ability now; () = it throws none."""
    from wp.model import class_view as cv
    t = a.throw
    if not t.get("count"):
        return ()
    from wp.model import actives as ac
    n = max(0, ac.formula_of(ch, t["count"], asked or 0))             # package 89B: "asked" = the number of the press
    dtype = str(t.get("type", ""))
    return (("%dd%d" % (n, int(t["die"])) if n else "", cv.formula_value(ch, t.get("flat", "0")),
             choice if dtype == CHOICE else dtype),)
