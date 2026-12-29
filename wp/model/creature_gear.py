"""What a creature has from its owner (package 89B; RULES/summons.md "A creature with things and a shared mode"), read only.

shared(ch, cr): the effects of the owner's abilities that belong to a mode of his (their condition is the tag of that mode,
    Creature.shares): on the creature they always act while it is on, whether the owner has the mode on or not.
places(ch, cr, ctx): its own size and the size of now (statuses, abilities, the mode); bonuses(...): the typed bonuses, the size among them;
sized(...): the die of an attack of its card for the size of now;
lines(...): what has no cell on the card (resistances, ways of moving, damage reduction) as words of the defence.
weapon_rows(...): an attack for every weapon in its things: its BAB, Str or Dex, the enchantment, the dice of its size.
bulk_off(ch): what the switched-off creatures weigh in the owner's bag.
"""
import re
from dataclasses import replace

from wp.core import bonuses as bo
from wp.core import derived as cdv
from wp.core import effects as ef
from wp.core import weapon_dice as wd
from wp.model import size_view as sv
from wp.model import summon_types as stt
from wp.rules_data import rules as rd

SIZE = "size_category"
RESIST, DR, SR, MOVE, PERCENT = "resist:", "dr", "spell_resistance", "move:", "percent:"
HELD = (RESIST, DR, SR, MOVE)
MEDIUM = "medium"
HIDE = "natural_armor_enhancement"
HIDE_BONUS = "natural_armor_bonus"      # Q710: a spell that gives natural armor
FIRST_DIE = re.compile(r"\b\d+d\d+\b")


def mode_effects(ch, tag):
    """(the name of the ability, the effect without its condition) of a mode of the character."""
    from wp.model import ability_choice as ach
    cond = "status_tag:" + tag
    return tuple((f.title or f.fid, replace(e, condition="")) for f in ch.feats for e in ach.effects(f) if e.condition == cond)


def shared(ch, cr):
    return mode_effects(ch, cr.shares) if cr.shares and cr.active else ()


def _effects(ch, cr, ctx, *targets):
    """(the effect, its number) of the owner's mode, its own abilities and its statuses (queue task 40)."""
    own = [e for f in cr.feats for e in f.effects] + [e for s in cr.statuses if ef.is_effective(s) for e in ef.effects_of(s)]
    return [(e, int(e.resolve(ctx))) for e in [e for _n, e in shared(ch, cr)] + own if e.target in targets]


def _own_place(cr):
    return cdv.LADDER.index(cr.size or MEDIUM)


def places(ch, cr, ctx, die=None):
    """(its own size, its size now) as places of derived.LADDER; die = the kind of an attack: with the steps of the die alone."""
    from wp.model import summons as sm
    moves = [(sm.value(ctx, cr.bigger) or 0)] if cr.bigger else []
    moves += [n for _e, n in _effects(ch, cr, ctx, sv.CATEGORY, sv.STEP)]
    if die is not None:
        moves += [n for e, n in _effects(ch, cr, ctx, sv.DIE) if sv.in_scope(e.scope, die)]
    moves += [max(0, cdv.LADDER.index(e.note) - _own_place(cr)) for e, n in _effects(ch, cr, ctx, sv.SIZE) if n and e.note in cdv.LADDER]
    return _own_place(cr), _own_place(cr) + sv.net(moves)


def bonuses(ch, cr, ctx):
    """The numbers of the card are those of its own size: a size changed is the difference."""
    out = [e.as_bonus(name, ctx) for name, e in shared(ch, cr)]
    own, now = (sv.placed(p) for p in places(ch, cr, ctx))
    if own != now:
        out += [bo.Bonus(cdv.size_mod(now) - cdv.size_mod(own), bo.FLAT, t, source=SIZE) for t in (bo.AC, bo.ATTACK)]
        out += [bo.Bonus(cdv.size_cmb(now) - cdv.size_cmb(own), bo.FLAT, t, source=SIZE) for t in (bo.CMB, bo.CMD)]
    return out


def natural_more(ch, cr, ctx):
    """The enhancement of its natural armor and the natural armor of a spell: the largest of each, on top of the number of the card."""
    return sum(max([0] + [n for _e, n in _effects(ch, cr, ctx, target)]) for target in (HIDE, HIDE_BONUS))


def sized(ch, cr, ctx, text, kind=sv.NATURAL):
    """The damage of an attack of its card ("1d8+4", "2d6 and poison"): its first die for the size it has now."""
    own, now = places(ch, cr, ctx, kind)
    return FIRST_DIE.sub(lambda m: wd.walk(m.group(), own, now), text, count=1) if own != now else text


def held(ch, cr, ctx):
    """{target: the largest value} of the shared effects without a cell of their own."""
    out = {}
    for _name, e in shared(ch, cr):
        if e.target.startswith(HELD):
            out[e.target] = max(out.get(e.target, 0), int(e.resolve(ctx)))
    return out


def guards(ch, cr, ctx):
    """The same as effects for the stand-in of the creature: its damage goes through its resistances."""
    from wp.core.effects import Effect
    return tuple(Effect(t, v) for t, v in sorted(held(ch, cr, ctx).items()) if t.startswith(RESIST) or t == DR)


def mode_buttons(ch, cr):
    """((feat, active), ...) of the mode the creature shares: what works only while the status of the mode is on."""
    if not cr.shares or not cr.active:
        return ()
    modes = {s.sid for s in ch.statuses if cr.shares in s.tags}
    return tuple((f, a) for f in ch.feats for a in f.actives if a.needs_status in modes)


def own_status(ch, st):
    """The status of the owner's press for the creature: its numbers are the owner's of now ("10 + level")."""
    from wp.model import derived_view as dv
    ctx = dv.context(ch)
    return replace(st, active=False, effects=tuple(replace(e, value=int(e.resolve(ctx)), condition="")
                                                   if not e.dice else e for e in st.effects))


def press_row(ch, cr, f, a, numbers, asked=None):
    """A button of the mode in the shape of an attack line (package 89B): what the card of the creature shows and throws."""
    kind, bonus, damage, dtype, touch = throw_row(ch, cr, a, numbers, asked) if a.throw else (stt.RANGED, None, "", "", False)
    return {"fid": f.fid, "aid": a.aid, "name": a.name, "text": a.text or f.text, "kind": kind, "bonus": bonus, "damage": damage,
            "base": bonus, "more": 0, "damage_more": 0, "dtype": dtype, "actions": int(a.actions or 0), "touch": touch,
            "save": "", "dc": None, "note": "", "spends": False, "bursts": False,
            "crit_range": rd.const("dice.d20_faces", ch), "crit_mult": rd.const("attack.default_crit_mult", ch)}


def throw_row(ch, cr, a, numbers, asked=None):
    """(kind, the number to hit or None, the damage, its type) of a button of the mode thrown by the creature."""
    from wp.model import throws as th
    from wp.model.creature_live import Context
    hit = str(a.throw.get("hit", ""))
    got = th.of_active(ch, a, asked=asked)
    dice, flat, dtype = got[0] if got else ("", 0, "")
    bonus = None
    if hit:
        kind = stt.MELEE if hit in (th.MELEE, th.MELEE_TOUCH) else stt.RANGED
        ctx = Context(ch, cr)
        bonus = (numbers["bab"] or 0) + ctx.get("own:str_mod" if kind == stt.MELEE else "own:dex_mod", 0)
        bonus += bo.total(bonuses_of(ch, cr, ctx), bo.ATTACK)
        return kind, bonus, "%s%s" % (dice, "%+d" % flat if flat else ""), dtype, hit in (th.MELEE_TOUCH, th.RANGED_TOUCH)
    return stt.RANGED, None, "%s%s" % (dice, "%+d" % flat if flat else ""), dtype, False


def bonuses_of(ch, cr, ctx):
    from wp.model import summons as sm
    return sm.bonuses(ch, cr, ctx)


# ------------------------------------------------------------------ the things in its hands
def _dice(ch, cr, it, ctx):
    if not (it.damage_small or it.damage_medium):
        return ""
    own, now = places(ch, cr, ctx, it.attack_kind or stt.MELEE)
    return wd.of_weapon(it.damage_small, it.damage_medium, own, now)


def weapon_rows(ch, cr, ctx, bab):
    """((CreatureAttack, the number to hit), ...) of the weapons it holds."""
    from wp.model import attack_view as av
    from wp.model import item_view as iv
    from wp.model import items as itm
    out = []
    for it in cr.inventory:
        if not it.groups or iv.is_armor(it) or not (it.damage_medium or it.damage_small):
            continue
        kind = it.attack_kind or stt.MELEE
        hit = ctx.get("own:dex_mod" if kind != stt.MELEE else "own:str_mod", 0)
        power = 0 if kind == stt.RANGED else av.str_damage(ctx.get("own:str_mod", 0), "two" if it.hands > 1 else "one")
        n = av.weapon_enchant(ch, it)
        more = max(n, itm.masterwork_attack(it))
        damage = "%s%s" % (_dice(ch, cr, it, ctx), "%+d" % (power + n) if power + n else "")
        out.append((stt.CreatureAttack(it.name, "", kind, "", damage, dtype=str(it.dmg_type or "").split(",")[0].strip(),
                                       crit_range=int(itm.crit_from(it)), crit_mult=int(it.crit_mult)),
                    (bab or 0) + hit + more))
    return tuple(out)


# ------------------------------------------------------------------ the weight of what is switched off
def bulk_off(ch):
    from wp.model import creature_live as cl
    from wp.model import summons as sm
    total = 0
    for cr in ch.creatures:
        now = cl.live(ch, cr)
        if not cr.active and now.weight_off:
            total += sm.value(cl.Context(ch, cr), now.weight_off) or 0
    return max(0, total)

