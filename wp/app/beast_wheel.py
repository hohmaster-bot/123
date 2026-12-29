"""The wheel of one creature (package 96.2; drawing ergo_switch_pet_wheel.html), without Qt: its attacks from the top clockwise, after them
its saves and CMB, equal slices; in the middle its name and HP. The slice of an attack: the inner part = the throw to hit and the damage,
the outer parts = the hit alone, the damage alone.

slices(tr, block) -> (Slice, ...); Disc = the radii 54 / 60-135 / 135-190 px at 100 %; at(dx, dy, disc, found) -> (number, part) or None."""
import math
from typing import NamedTuple, Tuple

from wp.app import creature_view as cv
from wp.app import radial as geo
from wp.i18n import numbers as num

BOTH, HIT, HURT, WHOLE = "both", "hit", "hurt", "whole"
ATTACK, SAVE, CMB, PRESS = "attack", "save", "cmb", "press"
MIDDLE, INNER, BIG, REACH = 54, 60, 135, 190
BEYOND = 24
MOST = 12                              # slices that can still be read


class Slice(NamedTuple):
    do: Tuple                          # (ATTACK, index) / (SAVE, key) / (CMB,)
    name: str
    number: str = ""                   # "+5"; "" = it rolls nothing
    hurt: str = ""                     # "1d6+1"
    tip: str = ""

    @property
    def parts(self):
        """The outer parts of an attack; an attack with one of the two is one whole slice."""
        return (HIT, HURT) if self.number and self.hurt else ()


def slices(tr, block):
    out = [Slice((ATTACK, i), name, hit, dmg, tip) for i, name, hit, dmg, tip in cv.attack_buttons(tr, block) if hit or dmg]
    low = [Slice((SAVE, k), name, n) for k, name, n in cv.save_buttons(tr, block)]
    if block["attack"]["cmb"] is not None:
        low.append(Slice((CMB,), tr("number.short.cmb"), num.signed(block["attack"]["cmb"]) or "+0"))
    return tuple(out[:MOST - len(low)] + low)


class Disc(NamedTuple):
    scale: float
    count: int

    @property
    def step(self):
        return geo.FULL / max(1, self.count)

    @property
    def middle(self):
        return MIDDLE * self.scale

    @property
    def inner(self):
        return INNER * self.scale

    @property
    def big(self):
        return BIG * self.scale

    @property
    def reach(self):
        return REACH * self.scale


def span(disc, i):
    return i * disc.step - disc.step / 2, i * disc.step + disc.step / 2


def half(disc, i, part):
    """The place of the outer part of an attack: the hit at the left (first clockwise), the damage after it."""
    a, b = span(disc, i)
    middle = (a + b) / 2
    return (a, middle) if part == HIT else (middle, b)


def at(dx, dy, disc, found):
    far = math.hypot(dx, dy)
    if not found or far < disc.inner or far > disc.reach + BEYOND * disc.scale:
        return None
    a, i = geo.angle(dx, dy), geo.sector(dx, dy, disc.count)
    if not found[i].parts:
        return i, WHOLE
    if far <= disc.big:
        return i, BOTH
    return i, HIT if (a - half(disc, i, HIT)[0]) % geo.FULL < disc.step / 2 else HURT
