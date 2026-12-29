"""A one-time change of any counter of the sheet, up or down (package 73, L2; RULES/buffs.md "One-time changes": the
owner: "any source may act on anything"). Used by the one-time part of a status (Status.one_shot), of an item or a
consumable (Item.on_use) and by the trigger actions change_resource / change_typed / add_injury_points.

Targets: NAMES (hp, temp_hp, balance, bp, spirit, mana, overload, comfort, attention, training, experience, ov, morale,
ot, pain, money), "pool:<id>", "slots:<circle>", "damage:<stat>", "drain:<stat>". A number that is computed (AC, speed,
a maximum ...) is no counter: an effect changes it.
Up: never above the maximum, nothing while a block_restore effect covers the resource (model/restores.add). Temporary HP
do not add up: the bigger stays. Down: not below 0; HP, morale and money may go below. A lowered value is a change, not a
hit: no reduction, no balance loss of HP, no overflow (Q507); the damage or the drain of a stat goes the way of every
stat damage (balance, OT, pain: edit_cmds.edit_ability).
apply(ch, target, n, source) -> the character. run(ch, rows, source) -> (character, {target: the real change}): a row with
`dice` becomes a note that waits for the number the player rolled (TYPED); the window asks it at once (app/typed_ask.py).
"""
from dataclasses import replace

from wp.commands.base import REGISTRY
from wp.core import effects as ef
from wp.core import pain as pn
from wp.core import triggers as tg
from wp.model import blocks as blk
from wp.model import derived_view as dv
from wp.model import feat_marks as fm
from wp.model import restores as rst
from wp.model.character import ABILITIES

NAMES = ("hp", ef.TEMP_HP, "balance", "bp", "spirit", "mana", "overload", "comfort", "attention", "training", "experience",
         "ov", "morale", "ot", "pain", "money")
PLAIN = {"overload": "overload", "attention": "attention", "training": "training", "ov": "ov", "ot": "trauma"}
CAPPED = {"bp": ("bp_current", dv.bp_pool), "comfort": ("comfort_current", dv.comfort_pool)}
POOL, SLOTS, DAMAGE, DRAIN = rst.POOL, "slots:", "damage:", "drain:"
STAT_FIELD = {DAMAGE: "damage", DRAIN: "permanent"}
TYPED = "change_typed"                 # the trigger action: the player types the number
TID = "one_time"                       # the note of a one-time part: asked at once, not a reminder of a trigger
NOTE_TEXT = "change.typed_note"        # its text key
MINUS = "-"                            # "-1d6": the typed number is taken away


def _slot(target):
    tail = target[len(SLOTS):] if target.startswith(SLOTS) else ""
    return int(tail) if tail.isdigit() else None


def _stat(target):
    for pre in STAT_FIELD:
        if target.startswith(pre) and target[len(pre):] in ABILITIES:
            return pre, target[len(pre):]
    return None


def targets(ch):
    """Every target of this character, in the order of the lists."""
    return (NAMES + tuple(POOL + p.pid for p in ch.pools) + tuple(SLOTS + str(c) for c in sorted(set(ch.slots) | set(dv.slot_pools(ch))))
            + tuple(pre + a for pre in STAT_FIELD for a in ABILITIES))


def value(ch, target):
    """The present value of a target; None = the character has no such counter."""
    if rst.valid(target):
        got = rst.get(ch, target)
        return got[0] if got is not None else None
    if target in PLAIN:
        return getattr(ch, PLAIN[target])
    if target in CAPPED:
        return getattr(ch, CAPPED[target][0])
    if _slot(target) is not None:
        p = ch.slots.get(_slot(target)) or dv.slot_pools(ch).get(_slot(target))
        return p.current if p is not None else None
    if _stat(target):
        pre, a = _stat(target)
        return getattr(ch.abilities[a], STAT_FIELD[pre])
    if target == "experience":
        from wp.model import experience as xp
        return xp.total(ch)
    return {ef.TEMP_HP: dv.temp_hp_total(ch), "morale": ch.morale_scale, "money": ch.coins,
            "pain": pn.entries_total(ch.pain)}.get(target)


def _restored(ch, target, n):
    if n > 0:
        return rst.add(ch, target, n)
    now = value(ch, target)
    return rst.put(ch, target, now + n if target == "hp" else max(0, now + n))


def _capped(now, top, n):
    """+n not above the maximum (a value over it stays), -n not below 0."""
    return max(now, min(top, now + n)) if n > 0 else max(0, now + n)


def _temp(ch, n):
    if n > 0:
        return replace(ch, temp_hp=ef.apply_temp_hp(ch.temp_hp, n, False))
    from wp.model import bridge
    v = bridge.to_vitals(ch)
    return bridge.from_vitals(ch, replace(v, temp_hp=max(0, v.temp_hp + n)))


def _pain(ch, n, source):
    if n > 0:
        return replace(ch, pain=pn.add(ch.pain, n, source))
    own = sum(e.amount for e in ch.pain if not e.permanent and e.amount > 0)
    return replace(ch, pain=pn.remove(ch.pain, min(own, -n)))


def apply(ch, target, n, source=""):
    n = int(n)
    if not n or value(ch, target) is None:
        return ch                          # a counter this character does not have: nothing to change
    resource = rst.valid(target) or target in CAPPED or _slot(target) is not None
    if n > 0 and resource and blk.restore_blocked(ch, target):
        return ch                          # only a resource is "restored": OT, pain ... come with "any" blocked too
    if rst.valid(target):
        new = _restored(ch, target, fm.healed(ch, n) if target == "hp" else n)
        if target == "hp":
            from wp.commands import combat_cmds
            new = combat_cmds._negative_hp(ch, new)
        return new
    if target in PLAIN:
        return replace(ch, **{PLAIN[target]: max(0, value(ch, target) + n)})
    if target in CAPPED:
        field, pool = CAPPED[target]
        return replace(ch, **{field: _capped(value(ch, target), pool(ch).max, n)})
    if _slot(target) is not None:
        c = _slot(target)
        now, stored = dv.slot_pools(ch).get(c), ch.slots.get(c)
        top = now.max if now else stored.max
        return _put_slot(ch, c, _capped((stored or now).current, top, n), top)
    if _stat(target):
        pre, a = _stat(target)
        now = value(ch, target)
        return REGISTRY["edit_ability"](ch, name=a, **{STAT_FIELD[pre]: max(0, now + n)}).state
    if target == "experience":
        return REGISTRY["add_experience"](ch, amount=n, note=source).state
    if target == "pain":
        return _pain(ch, n, source)
    if target == "money":
        return replace(ch, coins=ch.coins + n)
    if target == "morale":
        return REGISTRY["set_morale"](ch, delta=n).state if ch.in_combat else ch
    return _temp(ch, n)


def _put_slot(ch, c, current, top):
    if c not in ch.slots:                              # a circle of a class table (package 93)
        return replace(ch, slots_spent={**ch.slots_spent, c: top - current})
    slots = dict(ch.slots)
    slots[c] = replace(slots[c], current=current)
    return replace(ch, slots=slots)


def typed_total(amount, dice, typed):
    """The change of a typed row: the fixed part + the typed number ("-1d6": minus it)."""
    n = max(0, int(typed))
    return int(amount) + (-n if str(dice).strip().startswith(MINUS) else n)


def difference(before, after, names):
    """{target: the real change} of the targets that changed."""
    out = {}
    for t in names:
        a, b = value(before, t), value(after, t)
        if a is not None and b is not None and a != b:
            out[t] = b - a
    return out


def info(before, after, rows):
    """What a status changed at its start, for the result of the command (the journal)."""
    got = difference(before, after, dict.fromkeys(o.resource for o in rows))
    return {"changes": got} if got else {}


def run(ch, rows, source, held_temp=False):
    """held_temp: the positive temporary HP of a status are put by the caller (they live on the status)."""
    from wp.model import trigger_view as tv
    new = ch
    for o in rows:
        if o.dice.strip():
            if value(ch, o.resource) is not None:
                new = tv._add(new, [(source, tg.Trigger(TID, tg.MANUAL, NOTE_TEXT, TYPED, o.resource, int(o.amount),
                                                        {"dice": o.dice.strip()}))])
        elif not (held_temp and o.resource == ef.TEMP_HP and o.amount >= 0):
            new = apply(new, o.resource, o.amount, source)
    return new, difference(ch, new, dict.fromkeys(o.resource for o in rows))
