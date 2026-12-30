"""Attack records and weapon-group bonuses (RULES/weapons.md, combat.md, gear.md).

- An attack record = weapon + ONE chosen weapon group + grip + attack stat.
  Bonuses come ONLY from the chosen group; never from two groups at once; parent
  groups add no bonuses (levels and basics still follow D16).
- Attacks are shown only for weapons held in the hands, plus the unarmed attack (always) and the natural attacks
  (package 76, wp/model/natural.py).
- Up to two records are marked primary; a single visible weapon record is primary
  automatically. Passive group bonuses (balance regen +1, parry...) come from the
  primary records' groups; "Unarmed combat" bonuses always work, even when armed.
"""
from dataclasses import replace

from wp.catalog.weapons_catalog import BASIC, CONTACT, UNARMED_COMBAT
from wp.core import bonuses as bo
from wp.core import weapons as wpn
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model import natural
from wp.model.character import SHIELD, AttackRecord
from wp.rules_data import rules as rd

UNARMED = "unarmed"
TWO_HANDED = rd.ref("hands.two_handed")
MAX_PRIMARY = rd.ref("attack.max_primary")
PASSIVE_KEYS = ("parry", "balance_regen", "range_ft")


def node(ch, gid):
    for e in ch.weapons:
        if e.weapon.name == gid:
            return e
    return None


def is_basic(ch, gid):
    n = node(ch, gid)
    return gid == BASIC or (n is not None and n.weapon.basic)


def is_shield(item):
    return item.kind == SHIELD or bool(item.shield_type)


def attack_groups(item, ch=None):
    """Groups an item can attack with: its weapon groups (with ch: and every style of the sheet that names it, 87B); a shield without groups attacks as an
    improvised weapon of group Contact (owner, package 5). Other items: none."""
    own = tuple(item.groups) if ch is None else mst.groups(ch, item)
    if own:
        return own
    return (CONTACT,) if is_shield(item) else ()


def in_hands_ids(ch):
    return {it.iid for it in ch.items if itm.in_hand(it)}


def held_ids(ch):
    """Items in the hands, in list order (data for the UI: "in hands: sword A, shield A")."""
    return tuple(it.iid for it in ch.items if itm.in_hand(it))


def read(ch, r):
    """The record in force (package 84): a way the weapon no longer has counts as the automatic one. The stored record
    is not changed, so the old group back on the thing brings the old choice back."""
    it = next((x for x in ch.items if x.iid == r.item), None)
    if r.item == UNARMED or it is not None and itm.unarmed(it):          # package 102, A12: the bare hand by the way chosen or its best one
        way = mst.fist_way(ch, r.group)
        return r if way == r.group else replace(r, group=way)
    if it is None or natural.is_ref(r.item):
        return r
    allowed, plain = tuple(mst.ways(ch, it)) + attack_groups(it, ch), mst.way_group(r.group) or r.group
    if not allowed:
        return r
    if plain in allowed:
        way = mst.in_way(ch, it, plain)
        return r if way == r.group else replace(r, group=way)
    return replace(r, group=mst.auto_way(ch, it) or allowed[0])


def records(ch):
    """The stored attack records as they count now (read)."""
    return tuple(read(ch, r) for r in ch.attacks)


def is_unarmed(ch, iid):
    """The unarmed attack, a copy of its card (package 69 C) or a natural attack (package 76): needs nothing in the hands."""
    return iid == UNARMED or natural.is_ref(iid) or any(it.iid == iid and itm.unarmed(it) for it in ch.items)


def required_items(ch, record):
    """Items an attack record needs in the hands: its weapon (a double weapon is one item), plus
    the off-hand weapon of a two-weapon record. Unarmed needs no item."""
    need = [] if is_unarmed(ch, record.item) else [record.item]
    if record.twf and record.twf_off:
        off = next((r for r in ch.attacks if r.rid == record.twf_off), None)
        if off is not None and not is_unarmed(ch, off.item) and off.item not in need:
            need.append(off.item)
    return tuple(need)


def _unarmed_off(ch, record):
    if not (record.twf and record.twf_off):
        return False
    off = next((r for r in ch.attacks if r.rid == record.twf_off), None)
    return off is not None and is_unarmed(ch, off.item)


def attack_available(ch, record):
    """Can this attack record be used now (package 8 B)? Every weapon it needs must be in the hands
    (two-weapon: both, in any order; double weapon: the one weapon); an unarmed off-hand strike
    needs a free hand. Returns (bool, data) with ids, not text, so the UI can grey it out and say
    why: {"required": ids, "in_hands": ids, "missing": ids, "free_hand": bool}."""
    held = held_ids(ch)
    need = required_items(ch, record)
    missing = tuple(i for i in need if i not in held)
    from wp.model import weapon_props
    used = sum(weapon_props.hands(ch, it) for it in ch.items if itm.in_hand(it))
    free = used <= 1 if _unarmed_off(ch, record) else True
    ok = not missing and free
    return ok, {"required": need, "in_hands": held, "missing": missing, "free_hand": free}


def default_unarmed():
    return AttackRecord(rid=UNARMED, item=UNARMED, group=UNARMED_COMBAT)


def copies(ch):
    """The records of the edited copies of unarmed combat (package 69 C): always there, like the base one."""
    out = []
    for it in ch.items:
        if itm.unarmed(it) and it.iid != UNARMED:
            out += [r for r in ch.attacks if r.item == it.iid] or [
                AttackRecord(rid=it.iid, item=it.iid, group=UNARMED_COMBAT)]
    return out


def default_record(ch, it):
    """The attack of a weapon that has no record of its own yet (package 77): the weapon used the way with the highest
    mastery level (package 78, mastery.auto_way), two hands for a two-handed one, else one; None for a thing that is not
    a weapon (a shield gets a record by hand). Computed, never stored."""
    if not it.groups or itm.unarmed(it) or any(r.item == it.iid for r in ch.attacks):
        return None
    return AttackRecord(rid="weapon:" + it.iid, item=it.iid, group=mst.auto_way(ch, it),
                        grip="two" if it.hands == TWO_HANDED else "one")


def visible(ch):
    """Records of weapons in the hands (a weapon without one: default_record), the unarmed record (explicit or default)
    and its copies, the natural attacks."""
    held = {i for i in in_hands_ids(ch) if not is_unarmed(ch, i)}
    out = [r for r in records(ch) if r.item in held]
    out += [r for r in (default_record(ch, it) for it in ch.items if it.iid in held) if r is not None]
    unarmed = [r for r in ch.attacks if r.item == UNARMED]
    out += [read(ch, r) for r in unarmed or [default_unarmed()]]
    return tuple(out + [read(ch, r) for r in copies(ch)]) + natural.records(ch)


def primary(ch):
    """Primary records among visible weapon records: the marked ones (max 2), or the
    single visible weapon record automatically."""
    weapon_recs = [r for r in visible(ch) if not is_unarmed(ch, r.item)]
    marked = [r for r in weapon_recs if r.primary][:MAX_PRIMARY]
    if marked:
        return tuple(marked)
    if len(weapon_recs) == 1:
        return tuple(weapon_recs)
    return ()


def _no_parry(ch, record):
    for it in ch.items:
        if it.iid == record.item:
            return it.no_parry
    return False


def group_picks(ch, gid):
    """The picks that count for a group: attack, damage, crit, parry, HP and hardness all read them here (package 85:
    a weapon by its name also has what it takes from the group it continues, mastery.picks_of)."""
    return tuple(p for p, _from in mst.picks_of(ch, gid))


def main_record(ch, iid):
    """The item's main attack record: every record of an item is a main record (package 12 B); with several,
    the primary one, else the first (assumption Q76). None if the item has no record."""
    recs = [r for r in records(ch) if r.item == iid]
    marked = [r for r in recs if r.primary]
    return (marked or recs or [None])[0]


def item_record(ch, iid):
    """The record whose group and picks change the item's HP and hardness: its main record
    (package 9 F; package 12: the primary record, else the first)."""
    return main_record(ch, iid)


def pick_group(ch, item):
    """The group whose picks reach the item, "" = none. A weapon (package 79, owner Q524): only while it is in the
    hands, and then the way it is used with now, chosen (its record) or automatic (mastery.auto_way), a record or not.
    A shield, and a thing that is no weapon: the group of its main record, as before (package 8)."""
    r = item_record(ch, item.iid)
    if is_shield(item) or not item.groups or itm.unarmed(item):
        return r.group if r is not None else ""
    if not itm.in_hand(item):
        return ""
    return r.group if r is not None else mst.auto_way(ch, item)


def item_picks(ch, item):
    """Mastery picks that change the item's HP and hardness (weapons.md "weapon HP +1",
    "durability +30% / +70%"): the picks of pick_group. A shield attacks through group Contact by default, so Contact
    picks reach a shield the same way (package 8, D2)."""
    gid = pick_group(ch, item)
    return group_picks(ch, gid) if gid else ()


def passive_groups(ch):
    """Groups whose passive bonuses apply: primary records' groups + Unarmed combat (always).
    Each group counts once."""
    seen = []
    for gid in [r.group for r in primary(ch)] + [mst.fist_way(ch)]:
        if gid not in seen:
            seen.append(gid)
    return tuple(seen)


def passive_bonuses(ch, key):
    """Passive group bonuses as FLAT bonuses (stacked by bonuses.py: flat adds)."""
    out, seen = [], set()
    no_parry = {r.group for r in primary(ch) if _no_parry(ch, r)}
    for gid in passive_groups(ch):
        if key == "parry" and gid in no_parry and gid != UNARMED_COMBAT and mst.way_key(gid) != mst.FIST:
            continue            # a weapon that cannot parry gives no parry from its group (empty hand instead)
        picks = []
        for p, base in mst.picks_of(ch, gid):    # a pick taken from a group that counts here too is one pick
            if (base or gid, p.slot) not in seen:
                seen.add((base or gid, p.slot))
                picks.append(p)
        v = wpn.mastery_flat(picks).get(key, 0)
        if v:
            out.append(bo.Bonus(v, bo.FLAT, bo.AC if key == "parry" else "passive", source=gid))
    return out


def passive(ch, key):
    """Total passive bonus of one kind (parry, balance_regen, range_ft)."""
    return bo.stack(passive_bonuses(ch, key))
