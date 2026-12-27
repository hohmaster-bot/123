"""The movements of the round (package 87A M; RULES/combat.md "Movement"). Character.moves_round = the movements of this
round, moves_last_round = of the round before; both count only in combat.

A movement is the button "Movement" (one action) or the press of a thing with the mark `moves` (a technique, an ability,
a spell). A press reads its numbers first and counts its movement after: the movement inside a technique is for the next
press, never for itself. A status with ends_on_move goes at a movement, also out of combat."""
from dataclasses import replace

from wp.core import effects as ef


def ending(ch):
    """The names of the statuses the next movement takes away."""
    return tuple(ef.shown_name(s) for s in ch.statuses if s.ends_on_move and ef.is_effective(s))


def moved(ch, n=1):
    """ch after n movements."""
    if n <= 0:
        return ch
    if ch.in_combat:
        ch = replace(ch, moves_round=ch.moves_round + n)
    if ending(ch):
        ch = replace(ch, statuses=tuple(ef.deactivate(s) if s.ends_on_move and ef.is_effective(s) else s
                                        for s in ch.statuses))
    return ch


def pressed(ch, thing, info=None):
    """ch after a press of `thing` (a record or None): one movement when it has the mark."""
    if thing is None or not getattr(thing, "moves", False):
        return ch
    if info is not None:
        info["moved"] = 1
    return moved(ch)


def of_source(ch, source):
    """The feat a status came from ("feat:<id>"), for the mark of an ability switched on as a status."""
    kind, _sep, fid = str(source or "").partition(":")
    return next((f for f in ch.feats if f.fid == fid), None) if kind == "feat" else None


def new_round(ch):
    return replace(ch, moves_last_round=ch.moves_round, moves_round=0, round_uses={})


def clear(ch):
    """The start and the end of a combat."""
    return replace(ch, moves_last_round=0, moves_round=0, round_uses={}, combat_uses={})


def still(ch):
    return not ch.moves_round and not ch.moves_last_round


# ------------------------------------------------------------------ the presses of one technique in this round
def uses(ch, mid):
    return int(ch.round_uses.get(mid, 0))


def used(ch, mid):
    """ch after one more press of the technique mid; counted only in combat."""
    return replace(ch, round_uses=dict(ch.round_uses, **{mid: uses(ch, mid) + 1}),
                   combat_uses=dict(ch.combat_uses, **{mid: in_combat(ch, mid) + 1})) if ch.in_combat else ch


def in_combat(ch, mid):
    """Package 87D N11: its presses in this combat."""
    return int(ch.combat_uses.get(mid, 0))


ANY = "*"                              # package 93: every attack of this combat is counted under this name


def attacked(ch):
    """ch after an attack of a combat, whatever it was made with."""
    return replace(ch, combat_uses=dict(ch.combat_uses, **{ANY: in_combat(ch, ANY) + 1})) if ch.in_combat else ch


def first_attack(ch):
    """Package 93: a combat is on and nobody was attacked yet."""
    return bool(ch.in_combat) and not in_combat(ch, ANY)
