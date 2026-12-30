"""Progression and narrative purchases (RULES/progression.md, training.md, injuries.md, narrative.md; package 15):
level_up, exchange_comfort, remove_ot_comfort, remove_ot_attention, raise_heal_rating, buy_attention_course,
buy_reaction, buy_seed, sprout_seed, make_language_native, promote_skill, buy_professionalism.
Only source "training" spends training points; no refunds anywhere."""
import math
from dataclasses import replace

from wp.commands.base import CommandError, command, commit, condition, pay_training
from wp.model import attention as att
from wp.model import classes as klass
from wp.core import injuries as inj
from wp.core import skills as sk
from wp.core import training as tr
from wp.model import derived_view as dv
from wp.model import ids
from wp.model.character import Seed
from wp.rules_data import rules as rd

HALF = 0.5                             # round half up (not a rule number: the rounding itself)


def _pay(ch, cost, source):
    return pay_training(ch.training, cost, source)


def attention_value(ch, stat, exchange):
    """What 1 attention is worth: max(2, stat mod) + the attention course of this exchange (training.md)."""
    return inj.attention_value(dv.ability_mod(ch, stat)) + att.course(ch, exchange)


HIT_DIE_DEFAULT = rd.ref("progression.hit_die_default")
HIT_DIE_MIN = rd.ref("progression.hit_die_min")
HIT_DIE_DEFAULT_USED = "hit_die_default_used"
HIT_DIE_MIN_USED = "hit_die_min_used"
NOT_ENOUGH_EXPERIENCE = "not_enough_experience"
REMIND_TRAINING = "exp.remind.training"
REMIND_CLASS = "class.remind.left"
REMIND_DRIVES = "drive.remind.distribute"


def class_left(ch):
    """How many points or choices of the class groups are not taken."""
    from wp.model import class_view
    return sum(cap - taken for g, (taken, cap) in class_view.groups(ch).items() if cap is not None and taken < cap)


@command
def level_up(ch, hp_roll=None, note="", at="", training=True):
    """Level +1 (progression.md "Level up", package 33): needs exp.level_cost experience and SPENDS it (a log entry of
    kind "level_up"; the rest stays), +100 * NEW level training, and the player's hit-die roll for the new level
    (at least progression.hit_die_min, at most the die; edit later with set_hp_roll or edit mode). No level cap
    (owner, Q103). Without a roll the die counts 1 and the result carries the warning "hit_die_default_used"
    (package 17, Q111); a roll below the minimum counts the minimum (warning "hit_die_min_used"). Max HP grows; the
    current HP is not healed (Q111). training=False (package 101, A7: the line of the window is unticked) = no training. Reminders: distribute the drive points, "you got X training"."""
    from wp.commands import xp_cmds                    # the level history and the cost (packages 26 C, 33)
    from wp.model import experience as xp
    if not xp.can_level_up(ch):
        raise CommandError("not enough experience: have %d, need %d" % (xp.total(ch), int(xp.LEVEL_COST)),
                           NOT_ENOUGH_EXPERIENCE, values=(xp.total(ch), int(xp.LEVEL_COST)))
    warnings = ()
    if hp_roll is None:
        hp_roll, warnings = HIT_DIE_DEFAULT, (HIT_DIE_DEFAULT_USED,)
    roll = int(hp_roll)
    if roll < int(HIT_DIE_MIN):
        roll, warnings = int(HIT_DIE_MIN), warnings + (HIT_DIE_MIN_USED,)
    die = klass.hit_die(ch)            # the class die when a class is set (package 25 B)
    if roll > die:
        raise CommandError("hit-die roll must be 1..%d" % die, "hit_die_roll_must", values=(die,))
    level = ch.level + 1
    gain = tr.level_up_training(level) if training else 0
    new = replace(ch, level=level, hp_rolls=ch.hp_rolls + (roll,), training=ch.training + gain)
    new = xp_cmds.add_history(new, level, roll, note, at)      # the XP at that moment, before the cost
    new = xp_cmds.spend_for_level(new, note, at)
    more = class_left(new)                    # package 89B: the new points / choices of the class are said too
    told = ((REMIND_CLASS, (more,)),) if more > class_left(ch) else ()
    return commit(new, "level_up", "level %d, training +%d" % (level, gain),
                  {"level": level, "training": gain, "roll": roll, "warnings": warnings,
                   "reminders": ((REMIND_DRIVES, ()),) + (((REMIND_TRAINING, (gain,)),) if gain else ()) + told})


@command
def exchange_comfort(ch, n=1):
    """n comfort -> n * ((level + 1) * 5 + effects "comfort_rate_bonus") training (training.md "Comfort for training")."""
    n = int(n)
    if n < 1:
        raise CommandError("exchange at least 1 comfort", "exchange_least_1_comfort")
    if ch.comfort_current < n:
        raise CommandError("not enough comfort: have %d, exchange %d" % (ch.comfort_current, n), "not_enough_comfort_have", values=(ch.comfort_current, n))
    gain = n * tr.comfort_rate(dv.comfort_exchange_level(ch), dv.comfort_rate_bonus(ch))   # effect "comfort_rate_bonus" (package 16 G2)
    return commit(replace(ch, comfort_current=ch.comfort_current - n, training=ch.training + gain), "exchange_comfort",
                  "comfort -%d, training +%d" % (n, gain), {"training": gain})


@command
def remove_ot_comfort(ch, n=1):
    """n comfort -> -3 OT each (injuries.md); OT never below 0."""
    n = int(n)
    if n < 1:
        raise CommandError("spend at least 1 comfort", "spend_least_1_comfort")
    if ch.comfort_current < n:
        raise CommandError("not enough comfort: have %d, spend %d" % (ch.comfort_current, n), "not_enough_comfort_have", values=(ch.comfort_current, n))
    if ch.trauma <= 0:
        raise CommandError("no OT to remove", "no_ot_remove")
    trauma = max(0, ch.trauma - n * inj.COMFORT_OT)
    return commit(replace(ch, comfort_current=ch.comfort_current - n, trauma=trauma), "remove_ot_comfort",
                  "comfort -%d, OT %d -> %d" % (n, ch.trauma, trauma), {"removed": ch.trauma - trauma})


@command
def remove_ot_attention(ch, n=1):
    """n attention -> -(max(2, Str mod) + attention course) OT each (injuries.md); OT never below 0."""
    n = int(n)
    if n < 1:
        raise CommandError("spend at least 1 attention", "spend_least_1_attention")
    if ch.attention < n:
        raise CommandError("not enough attention: have %d, spend %d" % (ch.attention, n), "not_enough_attention_have", values=(ch.attention, n))
    if ch.trauma <= 0:
        raise CommandError("no OT to remove", "no_ot_remove")
    trauma = max(0, ch.trauma - n * attention_value(ch, "str", "ot"))
    return commit(replace(ch, attention=ch.attention - n, trauma=trauma), "remove_ot_attention",
                  "attention -%d, OT %d -> %d" % (n, ch.trauma, trauma), {"removed": ch.trauma - trauma})


@command
def raise_heal_rating(ch, injury_id="", n=1):
    """n attention, each -> the injury's RL + (max(2, Str mod) + attention course) (injuries.md "Healing rating")."""
    j = next((x for x in ch.injuries if x.jid == injury_id), None)
    if j is None:
        raise CommandError("no injury with id %r" % (injury_id,), "no_injury_id", values=(injury_id,))
    if ch.attention < 1:
        raise CommandError("no attention", "no_attention")
    n = _spend_attention(ch, n)                    # package 86: several at once
    up = n * attention_value(ch, "str", "heal")
    injuries = tuple(replace(x, heal_rating=x.heal_rating + up) if x.jid == injury_id else x for x in ch.injuries)
    return commit(replace(ch, attention=ch.attention - n, injuries=injuries), "raise_heal_rating",
                  "%s RL +%d" % (injury_id, up), {"rl": j.heal_rating + up})


@command
def buy_attention_course(ch, exchange="", source=tr.TRAINING):
    """The attention course of one exchange +1 for 200 (training.md, package 87A). "" (a draft or a quick button of an
    earlier version) = one more that is not shared out yet."""
    pay = _pay(ch, tr.ATTENTION_COURSE_COST, source)
    if not exchange:
        new = replace(ch, attention_course=ch.attention_course + 1, training=pay)
        have = new.attention_course
    else:
        have = att.own(ch, _exchange(exchange)) + 1
        new = replace(ch, attention_courses=dict(ch.attention_courses, **{exchange: have}), training=pay)
    return commit(new, "buy_attention_course", "attention course %s %d" % (exchange, have),
                  {"cost": tr.ATTENTION_COURSE_COST})


def _exchange(exchange):
    if exchange not in att.EXCHANGES:
        raise CommandError("no exchange of attention %r" % (exchange,), "not_allowed", values=(exchange,),
                           allowed=att.EXCHANGES)
    return exchange


@command
def share_attention_course(ch, exchange="", n=1):
    """n courses bought before package 87A (common for every exchange) go to one exchange; free."""
    n, exchange = int(n), _exchange(exchange)
    if not 1 <= n <= ch.attention_course:
        raise CommandError("only %d courses are not shared out" % ch.attention_course, "no_free_course",
                           values=(ch.attention_course,))
    new = replace(ch, attention_course=ch.attention_course - n,
                  attention_courses=dict(ch.attention_courses, **{exchange: att.own(ch, exchange) + n}))
    return commit(new, "share_attention_course", "attention course: %d to %s" % (n, exchange))


@command
def buy_reaction(ch, source=tr.TRAINING):
    """+1 reaction = 200 * the new number of reactions (training.md)."""
    cost = tr.reaction_cost(ch.reactions)
    new = replace(ch, reactions=ch.reactions + 1, training=_pay(ch, cost, source))
    return commit(new, "buy_reaction", "reactions %d for %d" % (new.reactions, cost), {"cost": cost})


@command
def buy_seed(ch, name="", source=tr.TRAINING):
    """A new seed for 200 (training.md "Seeds"); the id is made from the name."""
    if not name:
        raise CommandError("a seed needs a name", "seed_needs_name")
    seed = Seed(ids.make_id(name, (s.sid for s in ch.seeds)), name)
    new = replace(ch, seeds=ch.seeds + (seed,), training=_pay(ch, tr.SEED_COST, source))
    return commit(new, "buy_seed", "seed %s" % seed.sid, {"cost": tr.SEED_COST, "sid": seed.sid})


@command
def sprout_seed(ch, seed_id="", source=tr.TRAINING):
    """Sprout a seed for 200 (training.md); the quirk itself is obtained narratively (not modelled)."""
    seed = next((s for s in ch.seeds if s.sid == seed_id), None)
    if seed is None:
        raise CommandError("no seed %r" % (seed_id,), "no_seed", values=(seed_id,))
    if seed.sprouted:
        raise CommandError("seed %s has already sprouted" % seed_id, "seed_has_already_sprouted", values=(seed_id,))
    seeds = tuple(replace(s, sprouted=True) if s.sid == seed_id else s for s in ch.seeds)
    new = replace(ch, seeds=seeds, training=_pay(ch, tr.SPROUT_COST, source))
    return commit(new, "sprout_seed", "seed %s sprouted" % seed_id, {"cost": tr.SPROUT_COST})


@command
def make_language_native(ch, lid="", source=tr.TRAINING):
    """Make a known language native: the first native free, 50 while natives < Int mod, else 100 (training.md)."""
    lang = next((x for x in ch.languages if x.lid == lid), None)
    if lang is None:
        raise CommandError("no language %r" % (lid,), "no_language", values=(lid,))
    if lang.native:
        raise CommandError("%s is already native" % lid, "already_native", values=(lid,))
    cost = tr.native_language_cost(dv.natives(ch), dv.ability_mod(ch, "int"))
    langs = tuple(replace(x, native=True) if x.lid == lid else x for x in ch.languages)
    new = replace(ch, languages=langs, training=_pay(ch, cost, source))
    return commit(new, "make_language_native", "%s native for %d" % (lid, cost), {"cost": cost})


@command
def promote_skill(ch, name="", to_tier=sk.ADVANCED, source=tr.TRAINING):
    """Normal -> advanced (40 + 20 * other advanced or specialized), advanced -> specialized (200 + 50 * other
    specialized); normal -> specialized pays both (skills.md)."""
    if to_tier not in (sk.ADVANCED, sk.SPECIALIZED):
        raise CommandError("to_tier must be advanced or specialized", "tier_must_advanced_specialized")
    from wp.model import ability_choice as ach
    counted = ach.skills(ch)                 # package 49 (Q365): a counted tier is held (and counts as "other")
    s = next((x for x in counted if x.name == name), None)
    if s is None:
        raise CommandError("no skill %r" % (name,), "no_skill", values=(name,))
    if sk.TIERS.index(to_tier) <= sk.TIERS.index(s.tier):
        raise CommandError("%s is already %s" % (name, s.tier), "already_promoted", values=(name, s.tier))
    try:
        cost = sk.tier_cost(counted, name, to_tier)
    except ValueError as e:
        raise CommandError(str(e), "rule_refused")
    skills = tuple(replace(x, tier=to_tier) if x.name == name else x for x in ch.skills)
    new = replace(ch, skills=skills, training=_pay(ch, cost, source))
    return commit(new, "promote_skill", "%s -> %s for %d" % (name, to_tier, cost), {"cost": cost})


def _prof_pack(class_id, n):
    """(pack, entries, grants) of the shipped professionalism pack of a class and number (package 49)."""
    from wp.catalog import packs
    from wp.catalog import store as cs
    cat = cs.load_shipped(packs.KIND)
    for e in (cat.entries if cat else ()):
        if e.get("pack_kind") == "class_prof" and e.get("class") == class_id and int(e.get("number", 0)) == n:
            p = packs.params(e, packs.shipped_get())
            return p["pack"], p["entries"], p["grants"]
    return {"id": "%s_prof_%d" % (class_id, n), "pack_kind": "class_prof", "class": class_id, "number": n}, (), ()


@command
def buy_professionalism(ch, skills=(), class_skill_points=0, source=tr.TRAINING, pack=None, entries=(), grants=()):
    """Professionalism 300 (training.md, Q29): 1 / 2 / 3 / 4 class skills become specialized for classes with 2+ / 4+ /
    6+ / 8+ skill points; only for classes WITHOUT their own professionalism (not checkable yet: no class data,
    Q104). Package 45 (owner Q105): bought at most <character level> times (Character.professionalism counts them).
    Package 46 (owner Q337: no class skill lists in the classes): the chosen skills are any skills. A class with its own
    professionalism (package 45, assumption Q333): the purchase takes no skills (the class text says what it gives;
    its numbers read the count `professionalism`) and costs the same constant.
    Package 49 (owner): a class with its own professionalism buys BY NUMBER: the same code path as Buy of the pack
    "Professionalizm <Klass> N" of number count + 1 (pack_cmds.prof_take: the abilities of that number, the reminder,
    warnings instead of refusals, also above the level); pack / entries may be given by the Session, else the
    shipped pack of the class and number is used (none: the count and the price only)."""
    if klass.own_professionalism(ch) and not tuple(skills):
        from wp.commands import pack_cmds
        if not pack:
            pack, entries, grants = _prof_pack(ch.class_id, ch.professionalism + 1)
        new, info = pack_cmds.prof_take(ch, pack, entries, grants, True, source)
        return commit(new, "buy_professionalism", "professionalism %d (class %s)" % (new.professionalism, ch.class_id),
                      info)
    if ch.professionalism + 1 > ch.level:
        condition("professionalism %d of %d (the character level)" % (ch.professionalism, ch.level),
                  "professionalism_limit", values=(ch.professionalism, ch.level))
    if klass.own_professionalism(ch):      # with skills (without them: prof_take above)
        raise CommandError("the class has its own professionalism", "class_own_professionalism",
                           values=(ch.class_id,))
    n = tr.professionalism_skills(class_skill_points)
    if n == 0:
        raise CommandError("professionalism needs a class with at least 2 skill points", "professionalism_needs_class_least")
    skills = tuple(skills)
    if len(skills) != n or len(set(skills)) != n:
        raise CommandError("choose exactly %d different skills (class skill points %d)" % (n, int(class_skill_points)), "choose_exactly_different_skills", values=(n, int(class_skill_points)))
    have = {x.name: x for x in ch.skills}
    for name in skills:
        if name not in have:
            raise CommandError("no skill %r" % (name,), "no_skill", values=(name,))
        if have[name].tier == sk.SPECIALIZED:
            raise CommandError("%s is already specialized" % name, "already_specialized", values=(name,))
    new_skills = tuple(replace(x, tier=sk.SPECIALIZED) if x.name in skills else x for x in ch.skills)
    new = replace(ch, skills=new_skills, professionalism=ch.professionalism + 1,
                  training=_pay(ch, tr.PROFESSIONALISM_COST, source))
    return commit(new, "buy_professionalism", "professionalism: %s" % ", ".join(skills),
                  {"cost": tr.PROFESSIONALISM_COST, "count": new.professionalism})


def _spend_attention(ch, n):
    n = int(n)
    if n < 1:
        raise CommandError("spend at least 1 attention", "spend_least_1_attention")
    if ch.attention < n:
        raise CommandError("not enough attention: have %d, spend %d" % (ch.attention, n), "not_enough_attention_have",
                           values=(ch.attention, n))
    return n


@command
def attention_to_training(ch, n=1):
    """Attention option 2 (training.md): per attention, training as if spending comfort = Dex mod / 2 (min 1, tenths).
    The attention course adds to the stat ((Dex mod + course) / 2). Training = floor(comfort * comfort rate)
    (assumption Q114)."""
    n = _spend_attention(ch, n)
    comfort = tr.attention_comfort_equivalent(dv.ability_mod(ch, "dex") + att.course(ch, "training"))
    rate = tr.comfort_rate(dv.comfort_exchange_level(ch), dv.comfort_rate_bonus(ch))
    tenths = int(rd.const("training.tenths_per_point", ch))     # review 5 F22: the constant, not a literal 10
    comfort_tenths = int(math.floor(comfort * tenths + HALF))   # "rounded to tenths" (training.md), half up
    gain = comfort_tenths * rate * n // tenths
    return commit(replace(ch, attention=ch.attention - n, training=ch.training + gain), "attention_to_training",
                  "attention -%d, training +%d" % (n, gain), {"training": gain, "comfort": comfort})


@command
def attention_to_base_points(ch, n=1):
    """Attention option 4 (training.md): 0.2 * Int mod base points per attention (min 0.4), fractions kept in
    Character.base_points_tenths; whole points add base slots (derived_view.base_slots). The attention course adds to
    the stat."""
    n = _spend_attention(ch, n)
    gain = tr.attention_base_tenths(n, dv.ability_mod(ch, "int") + att.course(ch, "base"))
    return commit(replace(ch, attention=ch.attention - n, base_points_tenths=ch.base_points_tenths + gain),
                  "attention_to_base_points", "attention -%d, base points +%d tenths" % (n, gain), {"tenths": gain})
