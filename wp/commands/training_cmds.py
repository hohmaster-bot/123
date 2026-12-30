"""Purchase commands (training.md): ability, skill rank, weapon grade, base slot,
shield and armor grades, languages.
Only source = training spends training points."""
from dataclasses import replace

from wp.commands import mastery_cmds as mc
from wp.commands.base import CommandError, command, commit, pay_training
from wp.model import classes as klass
from wp.core import skills as sk
from wp.core import training as tr
from wp.core import weapons as wpn
from wp.model import derived_view as dv
from wp.model import grades
from wp.model import ids
from wp.model import mastery as mst
from wp.model.character import Language


def _pay(ch, cost, source):
    return pay_training(ch.training, cost, source)


@command
def buy_ability(ch, name="str", source=tr.TRAINING):
    from wp.model import ability_sources as asrc
    a = ch.ability(name)
    cost = tr.ability_step_cost(a.base, asrc.race_part(ch, name))
    abilities = dict(ch.abilities)
    abilities[name] = replace(a, base=a.base + 1)
    new = replace(ch, abilities=abilities, training=_pay(ch, cost, source))
    return commit(new, "buy_ability", "%s +1 for %d (%s)" % (name, cost, source), {"cost": cost})


@command
def buy_skill_rank(ch, name="", target=None, source=tr.TRAINING):
    """Raise a skill to a TARGET rank (default: one above the current effective rank).
    Specialized: ranks up to the level are free and follow the level automatically
    (skills.md [OWNER]); only ranks above the level are paid, all in one command."""
    skills = list(ch.skills)
    i = next((k for k, s in enumerate(skills) if s.name == name), None)
    if i is None:
        raise CommandError("no skill %r" % (name,), "no_skill", values=(name,))
    from wp.model import ability_choice as ach
    s = replace(skills[i], tier=ach.skills(ch)[i].tier)      # package 49 (Q365): the counted tier
    have = sk.effective_ranks(s, ch.level)
    target = have + 1 if target is None else int(target)
    if target <= have:
        raise CommandError("%s already has rank %d" % (name, have), "already_has_rank", values=(name, have))
    cost = sk.ranks_cost(s.tier, have, target, ch.level)
    skills[i] = replace(skills[i], ranks=target)
    new = replace(ch, skills=tuple(skills), training=_pay(ch, cost, source))
    return commit(new, "buy_skill_rank", "%s rank %d -> %d for %d" % (name, have, target, cost), {"cost": cost})


@command
def buy_hp(ch, source=tr.TRAINING):
    """Max HP +1 for 50 (training.md): raises the hit-die HP only, never above die * level. The point
    goes to the first level whose roll is below the die."""
    i = next((k for k, v in enumerate(ch.hp_rolls) if v < klass.hit_die(ch)), None)
    if i is None or dv.hit_die_hp(ch) >= dv.hit_die_cap(ch):
        raise CommandError("hit-die HP already at the cap %d" % dv.hit_die_cap(ch), "hit_die_hp_already", values=(dv.hit_die_cap(ch),))
    rolls = ch.hp_rolls[:i] + (ch.hp_rolls[i] + 1,) + ch.hp_rolls[i + 1:]
    new = replace(ch, hp_rolls=rolls, training=_pay(ch, tr.HP_POINT_COST, source))
    return commit(new, "buy_hp", "hit-die HP +1 (level %d) for %d" % (i + 1, tr.HP_POINT_COST),
                  {"cost": tr.HP_POINT_COST})


@command
def set_hp_roll(ch, level=1, value=1):
    """Edit the hit-die HP of one level (progression.md): 1..die (no resources spent); package 51: the die of the class
    (classes.hit_die: the class die, else Character.hit_die), as level_up."""
    from wp.model import classes as klass
    level, value, die = int(level), int(value), klass.hit_die(ch)
    if not 1 <= level <= len(ch.hp_rolls):
        raise CommandError("no hit-die roll for level %d" % level, "no_hit_die_roll", values=(level,))
    if not 1 <= value <= die:
        raise CommandError("hit-die HP must be 1..%d" % die, "hit_die_hp_must", values=(die,))
    rolls = ch.hp_rolls[:level - 1] + (value,) + ch.hp_rolls[level:]
    return commit(replace(ch, hp_rolls=rolls), "set_hp_roll", "level %d hit-die HP = %d" % (level, value))


@command
def buy_weapon_grade(ch, wid="", source=tr.TRAINING, entry=None, parents=()):
    """+1 grade; a node not on the sheet comes there at level 0 in the same command (package 78, weapons.md
    "Training any group"): the caller passes its catalog entry and the entries of its parents."""
    ch = mc.ensure_node(ch, wid, entry, parents)
    catalog = ch.weapon_catalog()
    if catalog[wid].basic:
        raise CommandError("group Basic/simple cannot be trained", "group_basic_simple_cannot")
    if wpn.level(catalog, wid) >= wpn.MAX_LEVEL:
        raise CommandError("weapon already at level 12", "weapon_already_level_12")
    cost = wpn.grade_cost(catalog, wid)
    entries = tuple(replace(e, weapon=replace(e.weapon, grades=e.weapon.grades + 1))
                    if e.weapon.name == wid else e for e in ch.weapons)
    new = replace(ch, weapons=entries, training=_pay(ch, cost, source))
    name = mst.stored_title(new, wid)
    info = {"cost": cost, "name": name}
    if len(mst.slots(mst.level(new, wid))) > len(mst.slots(mst.level(ch, wid))):     # a bonus slot opened
        info["reminders"] = ((mc.REMIND_PICK, (name,)),)
    return commit(new, "buy_weapon_grade", "%s +1 grade for %d" % (wid, cost), info)


@command
def buy_base_slot(ch, source=tr.TRAINING):
    if ch.base_slots >= tr.base_max(ch.level):          # package 33: its own refusal (was a bare ValueError)
        raise CommandError("base is at max (%d)" % tr.base_max(ch.level), "base_at_max",
                           values=(tr.base_max(ch.level),))
    cost = tr.base_slot_cost(ch.base_slots, ch.level)
    new = replace(ch, base_slots=ch.base_slots + 1, training=_pay(ch, cost, source))
    return commit(new, "buy_base_slot", "base slot %d for %d" % (ch.base_slots + 1, cost), {"cost": cost})


def _next_grade(grades, current):
    i = grades.index(current)
    if i >= len(grades) - 1:
        raise CommandError("already at max grade", "already_max_grade")
    return grades[i + 1]


@command
def buy_shield_grade(ch, source=tr.TRAINING):
    """Shield proficiency: 100 per grade (none -> light -> heavy -> tower)."""
    have = grades.shield(ch)                   # package 87A2: also a given one; the next one is bought on top
    nxt = _next_grade(tr.SHIELD_GRADES, have)
    cost = tr.shield_grade_cost(have)
    new = replace(ch, shield_grade=nxt, training=_pay(ch, cost, source))
    return commit(new, "buy_shield_grade", "shield -> %s for %d" % (nxt, cost), {"cost": cost})


@command
def buy_armor_grade(ch, source=tr.TRAINING):
    """Armor proficiency: 250 per grade (none -> light -> medium -> heavy)."""
    have = grades.armor(ch)
    nxt = _next_grade(tr.ARMOR_GRADES, have)
    cost = tr.armor_grade_cost(have)
    new = replace(ch, armor_grade=nxt, training=_pay(ch, cost, source))
    return commit(new, "buy_armor_grade", "armor -> %s for %d" % (nxt, cost), {"cost": cost})


@command
def buy_language(ch, lid="", title="", native=False, projects=1, source=tr.TRAINING):
    """Language: non-native 30 * projects from the nearest native; native: first free, cheap 50 while natives < Int mod, else 100."""
    if not lid and not title:
        raise CommandError("language needs a name", "language_needs_name")
    lid = lid or ids.make_id(title, (lang.lid for lang in ch.languages))    # the player never types an id (D7)
    if any(lang.lid == lid for lang in ch.languages):
        raise CommandError("language already known: %r" % (lid,), "language_already_known", values=(lid,))
    try:
        cost = tr.language_cost(native, dv.natives(ch), dv.ability_mod(ch, "int"), projects)
    except ValueError as e:
        raise CommandError(str(e), "rule_refused")
    lang = Language(lid, title or lid, bool(native))
    new = replace(ch, languages=ch.languages + (lang,), training=_pay(ch, cost, source))
    return commit(new, "buy_language", "language %s%s for %d" % (
        lid, " (native)" if native else "", cost), {"cost": cost})


@command
def add_race_language(ch, title=""):
    """A language of the region the race names ("choose two languages of the region"): free, written in by hand (package 102, A8)."""
    title = str(title or "").strip()
    if not title:
        raise CommandError("language needs a name", "language_needs_name")
    if any(lang.name.casefold() == title.casefold() for lang in ch.languages):
        raise CommandError("language already known: %r" % (title,), "language_already_known", values=(title,))
    lid = ids.make_id(title, (lang.lid for lang in ch.languages))
    return commit(replace(ch, languages=ch.languages + (Language(lid, title, False),)), "add_race_language", "language %s of the race" % title, {"name": title})


@command
def buy_combat_basics(ch, wid="", source=tr.TRAINING, entry=None, parents=()):
    """Combat basics (weapons.md): 50 / 100 / 150 for scale 1 / 2 / 3, once per weapon node; raises it by
    5 - difficulty grades (the effect is the existing basics bump; never stacks over ancestors)."""
    before = ch
    ch = mc.ensure_node(ch, wid, entry, parents)
    w = ch.weapon_catalog()[wid]
    if w.basic:
        raise CommandError("group Basic/simple cannot be trained", "group_basic_simple_cannot")
    if w.basics:
        raise CommandError("%s already has combat basics" % wid, "already_has_combat_basics", values=(wid,))
    cost = wpn.basics_cost(w.scale)
    entries = tuple(replace(e, weapon=replace(e.weapon, basics=True)) if e.weapon.name == wid else e for e in ch.weapons)
    new = replace(ch, weapons=entries, training=_pay(ch, cost, source))
    name = mst.stored_title(new, wid)
    info = {"cost": cost, "name": name}
    if len(mst.slots(mst.level(new, wid))) > len(mst.slots(mst.level(before, wid))):
        info["reminders"] = ((mc.REMIND_PICK, (name,)),)
    return commit(new, "buy_combat_basics", "%s basics for %d" % (wid, cost), info)


@command
def buy_maneuver(ch, name="", source=tr.TRAINING, **fields):
    """New combat maneuver for 250 (training.md): an entry in the character maneuver list; the player sets its tags
    and numbers later with edit_maneuver. The difficulty rules of the text (0-3 levels harder, branch) are the GM's."""
    from wp.commands import maneuver_cmds
    res = maneuver_cmds.add_maneuver(ch, name=name, **fields)
    new = replace(res.state, training=_pay(ch, tr.MANEUVER_COST, source))
    return commit(new, "buy_maneuver", "maneuver %s for %d" % (res.info["mid"], tr.MANEUVER_COST),
                  {"cost": tr.MANEUVER_COST, "mid": res.info["mid"]})


@command
def buy_item_qualification(ch, iid="", to_level=0, source=tr.TRAINING):
    """Item qualification, tied to that item (gear.md "Qualification N"): 50 training per level (package 43 P4, owner
    decision 3: the levels unlock its qualification abilities). to_level 0 = up to the item's top level at once
    (50 * N from 0, as before); else up to that level (one level = 50). Refused without a qualification, above the
    top and at or below the level already bought."""
    from wp.model import items as itm
    it = ch.item(iid)
    top, now = itm.top_level(it), itm.qualification_level(it)
    if top <= 0:
        raise CommandError("%s needs no qualification" % it.name, "needs_no_qualification", values=(it.name,))
    goal = top if int(to_level) <= 0 else int(to_level)
    if goal > top:
        raise CommandError("%s has no qualification %d" % (it.name, goal), "qualification_above_top",
                           values=(it.name, goal, top))
    if goal <= now:
        raise CommandError("already qualified with %s" % it.name, "already_qualified", values=(it.name,))
    cost = tr.qualification_cost(goal - now)
    bought = replace(it, qualification_bought=goal, qualified=it.qualified or 0 < it.qualification_n <= goal)
    new = replace(ch, items=tuple(bought if x.iid == iid else x for x in ch.items), training=_pay(ch, cost, source))
    return commit(new, "buy_item_qualification", "%s qualification %d for %d" % (iid, goal, cost),
                  {"cost": cost, "level": goal})
