"""The size of a character as it is now, and the dice of what he strikes with (queue task 40, points 3 and 4; RULES/combat.md "Size and speed",
"The size and the dice"). Pure, computed on read; derived_view re-exports size_mod and size_cmb.

Effect targets: "size" (the word in the note: the size BECOMES that one; the larger of it and the race counts), "size_step" (so many steps
up or down) and "size_category" (steps up, package 89B), "weapon_die_step" (steps of the die alone, Effect.scope = which attacks).
Several of one direction do not add up, the largest counts; the largest up and the largest down are added with their signs. The own size
of the hero is no bonus: a large hero enlarged is huge."""
from wp.core import derived as cdv
from wp.core import weapon_dice as wd
from wp.model import blocks as blk
from wp.model import derived_view as dv
from wp.model import sheet_targets as stg

SIZE, CATEGORY, STEP, DIE = "size", "size_category", "size_step", "weapon_die_step"
NATURAL, MELEE_NATURAL = "natural", "melee_natural"
SCOPES = {MELEE_NATURAL: ("melee", NATURAL)}       # what a scope of several kinds of attack means; else the kind itself


def net(values):
    """The largest up and the largest down with their signs."""
    values = [int(v) for v in values]
    return max([0] + values) + min([0] + values)


def in_scope(scope, kind):
    """kind = melee / ranged / thrown / natural of the attack; "" = nothing is known of it: only what holds for every attack."""
    return not scope or bool(kind) and kind in SCOPES.get(scope, (scope,))


def moves(ch):
    out = [v for t in (CATEGORY, STEP) if stg._has(ch, t) for _src, v, _note in stg.entries(ch, t)]
    return out + [max(0, place - base(ch)) for _src, place in _said(ch, False)]       # "becomes large" is an enlargement: the largest one counts


def die_moves(ch, kind=""):
    ctx = dv.context(ch)
    return [e.resolve(ctx) for _src, e in blk.active_effects(ch) if e.target == DIE and in_scope(e.scope, kind)]


def _said(ch, own):
    """(source, place) of the effects "size"; own = those of the templates of the hero, else of everything that passes."""
    if not stg._has(ch, SIZE):
        return []
    mine = {t.tid for t in ch.templates}
    return [(src, cdv.LADDER.index(note)) for src, v, note in stg.entries(ch, SIZE) if v and note in cdv.LADDER and (src in mine) == own]


def base(ch):
    """The place of the own size: the race, or the larger one a template says."""
    return max([cdv.LADDER.index(ch.size)] + [place for _src, place in _said(ch, True)])


def placed(place):
    return cdv.LADDER[max(0, min(len(cdv.LADDER) - 1, place))]


def size(ch):
    return placed(base(ch) + net(moves(ch)))


def size_mod(ch):
    """Size to attack and AC: small +1, medium 0, large -1, huge -2 (combat.md)."""
    return cdv.size_mod(size(ch))


def size_cmb(ch):
    """Size to CMB and CMD: small -1, medium 0, large +1, huge +2 (opposite sign, combat.md)."""
    return cdv.size_cmb(size(ch))


def die(ch, small, medium, kind=""):
    """The die of a weapon with these two columns, or of an attack of the body (one column), in the hands of this character."""
    return wd.of_weapon(small, medium, cdv.LADDER.index(ch.size), base(ch) + net(moves(ch) + die_moves(ch, kind)))
