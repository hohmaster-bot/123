"""Two-weapon fighting (RULES/combat.md "Two-weapon fighting", Pathfinder TWF).

Penalties (the weapon one begins with / the other one; the hands play no part: owner, package 87B):
  normal              -6 / -10
  one of them light   -4 / -8
  TWF feat            -4 / -4
  light + TWF feat    -2 / -2
An unarmed strike is always light; the other end of a double weapon counts as light.
Both attacks are ONE combination (one action, one attack tag). Class/race effects
"twf_reduction" lower the penalty, never below 0 (never a bonus).
A double weapon: both ends do the full Str (his combat document, line 142), the other end the
second damage row.
"""
from dataclasses import dataclass, replace

from wp.catalog.feats_catalog import has_flag
from wp.catalog.weapons_catalog import is_light
from wp.core import effects as ef
from wp.model import attack_view as av
from wp.model import counted
from wp.model import hands as hd
from wp.model import records as rec
from wp.model import items as itm
from wp.model import derived_view as dv
from wp.model import feat_marks as fm
from wp.model import weapon_props as wpr
from wp.model.character import AttackRecord
from wp.rules_data import rules as rd

# rule numbers that were inline literals (package 20: data, wp/rules_data/constants.json)
TWF_WEAPONS = rd.ref("twf.weapons_needed")   # weapons in the hands for a two-weapon combination

TWF_FLAG = "twf"
REDUCTION = "twf_reduction"            # effect target: number that lowers both penalties
BASE = rd.ref("twf.base_penalties")
LIGHT_RELIEF = rd.ref("twf.light_relief")  # each penalty
FEAT_RELIEF = rd.ref("twf.feat_relief")  # primary, off hand


@dataclass(frozen=True)
class TwfView:
    main: av.AttackView                # marked "main"
    off: av.AttackView                 # marked "off"
    main_penalty: int
    off_penalty: int
    light_off: bool                    # one of the two is light
    feat: bool
    light_name: str = ""               # which one
    full: bool = False                 # the second one with all of the Str too (a double weapon)
    more: tuple = ()                   # queue task 65: the second and the third strike of the other hand


def penalties(light_off, feat, reduction=0):
    """(primary, off) penalties from the table, then effect reduction; never above 0."""
    main, off = BASE
    if light_off:
        main, off = main + LIGHT_RELIEF, off + LIGHT_RELIEF
    if feat:
        main, off = main + FEAT_RELIEF[0], off + FEAT_RELIEF[1]
    r = max(0, int(reduction))
    return min(0, main + r), min(0, off + r)


def reduction(ch):
    """Sum of twf_reduction effects of active statuses and feats (class / race features)."""
    bonuses = dv.effect_bonuses(ch)
    return sum(b.value for b in bonuses if b.target == REDUCTION)


def _with_penalty(view, pen):
    if not pen:
        return view
    return replace(view, to_hit=view.to_hit + pen, to_hit_lines=view.to_hit_lines + (av.Line("two-weapon", pen),))


def _record(ch, rid):
    for r in rec.records(ch):
        if r.rid == rid:
            return r
    raise KeyError("no attack record %r" % (rid,))


def _item(ch, iid, gid=None):
    """The card of the weapon; gid = as the group it is used with makes it (package 87D N8)."""
    if iid == av.UNARMED:
        return next((it for it in ch.items if it.iid == av.UNARMED), None)
    return ch.item(iid) if gid is None else wpr.card(ch, ch.item(iid), rec.read(ch, AttackRecord(rid="", item=iid, group=gid)).group)


def _penalised(first, second, light, feat, less=0, free=False):
    a, b = (0, 0) if free else penalties(light, feat, less)
    return _with_penalty(first, a), _with_penalty(second, b), a, b


def _more(ch):
    """The further strikes of the other hand (queue task 65): only with the first attack of the round, so that a series does not
    give them again; each one has the penalty of its number, -5, -10."""
    return 0 if ch.iterative_count else fm.off_strikes(ch)


def combination(ch, rid):
    """The two attacks of a record with the two-weapon toggle on. The record begins: it is the FIRST one (all of the Str,
    the smaller penalty), the other weapon the second (half of the Str), whatever hands they lie in; one light weapon
    of the two is enough for the relief (package 87B, owner). Both ends of a double weapon do the full Str."""
    main_rec = _record(ch, rid)
    if not main_rec.twf:
        raise ValueError("record %s has no two-weapon combination" % rid)
    main_item = _item(ch, main_rec.item, main_rec.group)
    first = av.attack(ch, replace(main_rec, grip=av.ONE))
    if main_rec.twf_off:
        off_rec = replace(_record(ch, main_rec.twf_off), grip=av.OFF)
        strike, lights = lambda c: av.attack(counted.later(c), off_rec), [x for x in (main_item, _item(ch, off_rec.item, off_rec.group)) if is_light(x)]
        light, name = bool(lights), next((x.name for x in lights if x is not None), "")
    else:                              # double weapon: the other end
        light, name = True, ""
        off_rec = AttackRecord(rid=main_rec.rid + ":off", item=main_rec.item, group=main_rec.group,
                               grip=av.ONE, stat=main_rec.stat)
        strike = lambda c: replace(av.attack(counted.later(c), off_rec), dice=av.dice_row(main_item, 2))      # noqa: E731
    feat = has_flag(ch, TWF_FLAG) or not main_rec.twf_off and main_item.twf_trained      # package 93: a staff that needs no feat
    first, second, a, b = _penalised(first, strike(ch), light, feat, reduction(ch))
    more = tuple(_with_penalty(strike(replace(ch, iterative_count=n)), b) for n in range(1, 1 + _more(ch)))
    return TwfView(main=first, off=second, main_penalty=a, off_penalty=b, light_off=light, feat=feat, light_name=name,
                   full=not main_rec.twf_off or has_flag(ch, fm.OFF_STR), more=more)


def paired(ch, sp, first, second, items):
    """The two attacks of a technique made with two weapons of one kind (Special.pair_*): (view, view)."""
    light = any(is_light(x) for x in items)
    got = _penalised(first, second, light, has_flag(ch, TWF_FLAG), reduction(ch) + max(0, int(sp.pair_less)), sp.pair_free)
    return got[:2]


def other_hand(ch, main_rec):
    """The record of the weapon in the other hand than the weapon of main_rec ("" = none, or more than one weapon); the
    attack the program itself gives a weapon without a record counts too (package 77)."""
    side = hd.side_of(ch, main_rec.item)
    if side not in hd.SIDES:
        return ""
    found = [r for r in rec.visible(ch) + ch.attacks if r.rid != main_rec.rid and r.item != main_rec.item
             and not rec.is_unarmed(ch, r.item) and hd.side_of(ch, r.item) == hd.other(side)]
    return found[0].rid if len({r.item for r in found}) == 1 else ""


def offered(ch, record):
    """Can this attack begin a double one (or does it): a double weapon, or a weapon with another one in the other hand."""
    if rec.is_unarmed(ch, record.item):
        return False
    return bool(record.twf or _item(ch, record.item, record.group).double or other_hand(ch, record))


def _stored(ch, rid):
    """The attack the program gives a weapon without a record, as a record (package 77)."""
    made = next((r for r in rec.visible(ch) if r.rid == rid and not rec.is_unarmed(ch, r.item)), None)
    return ch if made is None or any(r.rid == rid for r in ch.attacks) else replace(ch, attacks=ch.attacks + (made,))


def toggled(ch, rid, on=True, off=None):
    """The character whose record rid is a double attack / a single one; off None = the weapon in the other hand."""
    ch = _stored(ch, rid) if on else ch
    record = next((r for r in ch.attacks if r.rid == rid), None)
    if record is None:
        return ch
    if on and off is None:
        it = _item(ch, record.item, record.group)
        off = "" if it is not None and it.double else other_hand(ch, record)
    ch = _stored(ch, off) if on and off else ch
    return replace(ch, attacks=tuple(replace(r, twf=bool(on), twf_off=(off or "") if on else "") if r.rid == rid else r
                                     for r in ch.attacks))


def available(ch, record, off_rid=""):
    """Toggle allowed: a double weapon; two weapons in the hands; or an unarmed off-hand strike
    while at most one hand is used (an unarmed strike is always light)."""
    item = _item(ch, record.item, record.group)
    if item is not None and item.double and not off_rid:
        return True
    if off_rid:
        off = next((r for r in ch.attacks if r.rid == off_rid), None)
        if off is not None and off.item == av.UNARMED:
            return dv.hands_used(ch) <= 1
    held = [it for it in ch.items if itm.in_hand(it) and it.groups]
    return len(held) >= TWF_WEAPONS

