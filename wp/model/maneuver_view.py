"""Maneuver list view (RULES/combat.md "Maneuver list", package 12 B). Computed on read (D6).

- Weapon tags = all groups of the weapon (a shield without groups: Contact) + its weapon kind id
  (Item.wkind, the catalog card). The special tag "unarmed" matches the unarmed attack while it is
  possible: no weapon (an item with weapon groups) in the hands.
- tag_mode "any": one required tag is enough; "all": every required tag. No required tags: any
  weapon in the hands or the unarmed attack (assumption Q79).
- One entry PER matching weapon in the hands (numbers differ per weapon): that weapon's main attack
  record (records.main_record) with the maneuver's to-hit / damage (untyped) and its effects added to
  this attack only, by the usual stacking rules. A matching weapon without any attack record gives no
  numbers (reason "no_attack_record", assumption Q78).
- required_feat not owned -> unavailable ("feat_missing"). Losing a weapon never deletes a maneuver:
  it is only unavailable. Costs are shown, never spent. Reasons are ids for the UI.
- Package 83 C: a special attack (Maneuver.special) may say what it is made with, need a stance and have a price that
  cannot be paid now; its numbers come from model/special.py.
"""
from dataclasses import dataclass, field, replace
from typing import Any, Tuple

from wp.core import bonuses as bo
from wp.model import attack_kind as akd
from wp.model import attack_view as av
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model import movement
from wp.model import weapon_props as wpr
from wp.model import records as rec
from wp.model import special as spc
from wp.model import strike as stk
from wp.model import twf

UNARMED_TAG = "unarmed"
NO_MATCH = "no_matching_weapon"
FEAT_MISSING = "feat_missing"
NO_REACTIONS = "not_enough_reactions"     # package 22 A2
UNARMED_NOT_POSSIBLE = "unarmed_not_possible"
GROUP_LEVEL = "group_level_"              # + the level needed (package 79b): a maneuver of a group / style
NO_RECORD = "no_attack_record"
NEEDS_PAIR = "needs_pair"                 # package 87B: two weapons of one kind in the hands


@dataclass(frozen=True)
class ManeuverWeapon:
    item: str                          # item iid, or "unarmed"
    record: str                        # the main attack record used ("" = none)
    to_hit: int = 0
    damage: int = 0
    cmb: int = 0
    view: Any = field(default=None, compare=False)   # the attack these numbers are of (the copied roll, package 79b)
    need: int = 0                      # package 84: > 0 = not with this weapon, this level of the group is needed
    second: Any = field(default=None, compare=False)   # package 87B: the attack of the second weapon of a paired technique


@dataclass(frozen=True)
class ManeuverView:
    mid: str
    name: str
    available: bool
    weapons: Tuple[ManeuverWeapon, ...]
    reasons: Tuple[str, ...]           # ids: no_matching_weapon / feat_missing / unarmed_not_possible / no_attack_record
    cost: Tuple[int, int, int]         # (actions, balance, spirit): record only
    favorite: bool = False
    condition_tag: str = "none"
    granted_by: Tuple[str, ...] = ()   # feats whose granted_maneuvers list this maneuver


def counts_attack(m):
    """RULES/combat.md "A maneuver that is an attack" (package 80): the tick of the record; not said = on when it names
    weapon tags or has a to-hit number of its own."""
    if m.counts_attack is not None:
        return bool(m.counts_attack)
    if m.special is not None:                          # package 83 C: a special attack with a roll is an attack
        return m.special.roll != spc.NO_ROLL
    return bool(m.required_tags or m.to_hit)


def weapon_tags(item, ch=None):
    return set(rec.attack_groups(item, ch)) | ({item.wkind} if item.wkind else set())


def matches(m, tags):
    req = set(m.required_tags)
    if not req:
        return True
    return req <= tags if m.tag_mode == "all" else bool(req & tags)


def _held_weapons(ch):
    return [it for it in ch.items if itm.in_hand(it) and rec.attack_groups(it)]


def unarmed_possible(ch):
    """No weapon (an item with weapon groups) in the hands."""
    return not any(itm.takes_the_fist(it) for it in ch.items if itm.in_hand(it))


def _extra(ch, m):
    ctx = dv.context(ch)
    out = [bo.Bonus(m.to_hit, bo.FLAT, bo.ATTACK, source=m.name), bo.Bonus(m.damage, bo.FLAT, bo.DAMAGE, source=m.name)]
    sp = spc.of(m)
    if sp.per_use_hit or sp.per_use_damage:            # package 87A M7: grows with every use in the round
        n = movement.uses(ch, m.mid) + 1
        out += [bo.Bonus(n * sp.per_use_hit, bo.FLAT, bo.ATTACK, source=m.name),
                bo.Bonus(n * sp.per_use_damage, bo.FLAT, bo.DAMAGE, source=m.name)]
    more = spc.by_count(ch, m, None)                   # package 87D N1, N11
    late = sp.later_to_hit if movement.in_combat(ch, m.mid) else 0
    out += [bo.Bonus(more, bo.FLAT, bo.DAMAGE, source=m.name)] * bool(more) + [bo.Bonus(late, bo.FLAT, bo.ATTACK, source=m.name)] * bool(late)
    return out + [e.as_bonus(m.name, ctx) for e in m.effects]


def needed(ch, m, it):
    """The level a technique of a group needs with the weapon it: the larger of the level written at it and the one
    the weapon itself needs (its qualification, what takes away the -4); a group without qualification: the written
    one alone."""
    if it is None:
        return m.required_level
    return max(m.required_level, mst.needed(ch, m.required_group, it))


def _numbers(ch, m, item_id, record, it=None):
    need = 0
    if m.required_group:                               # package 84: its own level with every weapon
        have = mst.level_with(ch, it, m.required_group)
        want = needed(ch, m, it)
        need = want if have < want else 0
        way = mst.way_group(record.group)
        if (way or record.group) != m.required_group and (way or not mst.is_named(record.group)):
            record = replace(record, group=mst.in_way(ch, it, m.required_group))      # the way of THIS group, never of another one
    a = spc.view(ch, m, record, _extra(ch, m))
    return ManeuverWeapon(item=item_id, record=record.rid, to_hit=a.to_hit, damage=a.damage, cmb=a.cmb, view=a,
                          need=need)


def _the_way(ch, it, r, want):
    """The record used the way a technique needs (melee / ranged / thrown): as it is now, else by another group of the same thing
    (package 94 C7: a short spear of Spears and Throwing is one thing); None = the thing has no such way."""
    for group in (r.group,) + tuple(mst.in_way(ch, it, g) for g in mst.ways(ch, it) if g != (mst.way_group(r.group) or r.group)):
        if not want or akd.kind(r, wpr.card(ch, it, group)) == want:
            return r if group == r.group else replace(r, group=group)
    return None


def _unarmed_record(ch):
    return next((r for r in ch.attacks if r.item == rec.UNARMED), None) or rec.default_unarmed()


def _of_fist_style(ch, m):
    """Package 85: a technique of a style in which the bare hand works."""
    n = rec.node(ch, m.required_group) if m.required_group else None
    return n is not None and n.unarmed


def _pairs(ch, m):
    """Package 87B: the entries of a paired technique, one for each weapon it can begin with."""
    kinds = spc.of(m).pair_kinds
    found = [(it, it.iid, rec.main_record(ch, it.iid) or rec.default_record(ch, it)) for it in _held_weapons(ch)
             if it.wkind and (it.wkind in kinds or spc.ANY in kinds)]
    if spc.UNARMED in kinds and not dv.hands_used(ch):
        fist = (next((x for x in ch.items if x.iid == rec.UNARMED), None), rec.UNARMED, _unarmed_record(ch))
        found, pairs = [], [(fist, fist)]
    else:
        pairs = [(a, b) for a in found for b in found if a is not b and a[0].wkind == b[0].wkind]
    out, grip = [], av.ONE if spc.of(m).pair_full_str else av.OFF
    for (a, aid, ra), (b, bid, rb) in pairs:
        if ra is None or rb is None:
            continue
        first, second = _numbers(ch, m, aid, replace(ra, grip=av.ONE), a), _numbers(ch, m, bid, replace(rb, grip=grip), b)
        va, vb = twf.paired(ch, spc.of(m), first.view, second.view, (a, b))
        out.append(replace(first, to_hit=va.to_hit, view=va, second=vb, need=max(first.need, second.need)))
    return out


def view_one(ch, m):
    reasons = []
    entries = _pairs(ch, m)
    pair = bool(spc.of(m).pair_kinds)
    what = spc.of(m).with_what
    natural_only = spc.with_natural(m) and not pair
    if natural_only:
        entries += [_numbers(ch, m, r.item, r) for r in spc.natural_records(ch)]
    for it in () if pair or natural_only or what == spc.UNARMED else _held_weapons(ch):
        if what != spc.ANY and not matches(m, weapon_tags(it, ch)) or not spc.kind_fits(m, it.wkind):
            continue
        r = rec.main_record(ch, it.iid) or rec.default_record(ch, it)      # package 77: the attack the list shows
        if r is None:
            reasons.append(NO_RECORD)
            continue
        r = _the_way(ch, it, r, spc.of(m).only_way)
        if r is None:
            continue
        entries.append(_numbers(ch, m, it.iid, r, it))
    named = what == spc.UNARMED or what == spc.BY_TAGS and UNARMED_TAG in m.required_tags
    bare = not spc.of(m).only_way and what == spc.ANY or not spc.of(m).only_way and what == spc.BY_TAGS and (not m.required_tags or _of_fist_style(ch, m))
    if not pair and not natural_only and (named or bare and spc.kind_fits(m, rec.UNARMED)):
        if unarmed_possible(ch):
            fist = next((x for x in ch.items if x.iid == rec.UNARMED), None)
            entries.append(_numbers(ch, m, rec.UNARMED, _unarmed_record(ch), fist))
        elif named and not entries:
            reasons.append(UNARMED_NOT_POSSIBLE)
    if not entries and NO_RECORD not in reasons and UNARMED_NOT_POSSIBLE not in reasons:
        reasons.append(NEEDS_PAIR if pair else NO_MATCH)
    if m.required_feat and not any(f.fid == m.required_feat for f in ch.feats):
        reasons.append(FEAT_MISSING)
    if m.cost_reactions:
        from wp.commands import reaction_cmds
        if reaction_cmds.reactions_current(ch) < m.cost_reactions:
            reasons.append(NO_REACTIONS)
    low = bool(m.required_group) and (all(e.need for e in entries) if entries
                                      else mst.level(ch, m.required_group) < m.required_level)
    if low:
        reasons.append(GROUP_LEVEL + str(min((e.need for e in entries), default=m.required_level)))
    stops = tuple(x for x in spc.blocked(ch, m) if x != spc.SHORT + "reactions")
    reasons += stops
    ok = bool(entries) and FEAT_MISSING not in reasons and NO_REACTIONS not in reasons and not low and not stops
    return ManeuverView(mid=m.mid, name=stk.technique_name(ch, m), available=ok, weapons=tuple(entries), reasons=tuple(reasons),
                        cost=(m.cost_actions, m.cost_balance, m.cost_spirit), favorite=m.favorite,
                        condition_tag=m.condition_tag,
                        granted_by=tuple(f.fid for f in ch.feats if m.mid in f.granted_maneuvers))


def maneuver_view(ch):
    return tuple(view_one(ch, m) for m in ch.maneuvers)
