"""The throws a spell has (package 91; RULES/spells.md "Spell damage"), without Qt: THE one place that knows them.

A throw = one kind of thing (damage, healing, temporary HP, damage of a characteristic ...) for one case ("the undead",
"every round"). The first throw of a spell is its ordinary one; every button, cell, wheel and strip asks here for the
others. All of it is data of the entry (SpellDamage: what, case, times)."""
from wp.commands.spell_cmds import damage_component
from wp.model import spell_damage as sdm
from wp.model.class_types import WITH

NONLETHAL, HEAL = "nonlethal", "heal"
HURTS = ("", NONLETHAL)                 # a damage roll: pain and morale act on it, nothing else
AT_ONCE = ("", "living")                # a first throw of these cases follows the cast itself
# every "for whom or when" there is a word for (spell_case.<id>)
CASES = ("", WITH, "hit", "round", "undead", "living", "saved", "medium", "small", "large", "huge", "gargantuan",
         "colossal", "self", "evil", "good", "lawful", "chaotic", "neutral", "evil_outsider", "good_outsider",
         "lawful_outsider", "chaotic_outsider", "neutral_outsider", "good_target", "breath", "grapple", "end", "end2",
         "penalty", "object", "construct", "construct2", "through", "next_round", "first", "second", "third",
         "second_round", "third_round", "fourth_round", "moves", "plant", "plant_water", "struck", "fire_kind",
         "cold_kind", "water_kind", "crystal", "step", "thrown", "near10", "near20", "added", "transfer", "inside",
         "in_water", "day", "later", "after", "per_circle", "per_spell", "per_charge", "storm", "confused",
         "undead_light", "light_weak", "holy_weak", "silver_weak", "wall_hit", "fiend", "demon", "around", "explosion",
         "chill_edge", "chill_mid", "heat_edge", "heat_mid", "cave_in", "cave", "pinned", "berry", "one_step",
         "two_steps", "blown", "rolled", "vermin", "ferrous", "flaming", "miss", "ray", "your_faith", "sneak", "boat",
         "plume", "touch", "tsunami", "swell", "thing", "attacker", "limp", "enemy", "ally", "prone", "spirit", "wind",
         "square5", "square10", "square15", "claw", "bite", "dying", "shadow_plane", "divine", "splash", "eidolon",
         "poison", "copper", "silver", "gold", "platinum", "branches", "paralyzed", "saved_not", "bottom", "converted",
         "trapped", "current", "current_undead", "trample", "shapechanger")
MOST = 3                                # so many parts of a sector of a wheel can be read


def groups(ch, spell):
    """((part, ...), ...): the parts of every throw now (dicts of spell_damage.component); spell = a Spell, an entry or the
    parts themselves (a thing)."""
    raw = spell if isinstance(spell, (tuple, list)) else spell.get("damage", ()) if isinstance(spell, dict) else spell.damage
    if not raw or ch is None:
        return ()
    from wp.model import classes as klass
    mods, out = sdm.scores(ch), []
    for d in raw:
        try:
            out.append(sdm.component(damage_component(d), klass.caster_level(ch), mods))
        except Exception:                  # noqa: BLE001 - a broken damage is not shown (views never raise)
            continue
    return sdm.throws(out)


def what(group):
    return group[0]["what"]


def case(group):
    return "" if group[0]["case"] == WITH else group[0]["case"]


def times(group):
    return group[0]["times"]


def at_once(group):
    return case(group) in AT_ONCE


def word(tr, group):
    """"Damage", "Healing", "Damage of Strength" ..."""
    return tr("spell_what." + (what(group) or "damage"))


def small(text):
    return text[:1].lower() + text[1:]


def case_words(tr, group):
    return tr("spell_case." + case(group)) if case(group) else ""


def dice(group):
    """"3d6+2d6+5": the dice and the numbers of the throw, without what the state of the hero adds."""
    out = []
    for p in group:
        if p["dice_count"]:
            out.append("%dd%d" % (p["dice_count"], int(p["die_size"])))
        if p["flat"]:
            out.append("%d" % p["flat"])
    return "+".join(out).replace("+-", "-") or "0"


def full(tr, group):
    """"5d6 fire", "healing 1d8+5 (the living)", "3 x 1d4+1 force": for the list and the hover."""
    from wp.i18n import numbers as num
    said = []
    for p in group:
        n = "%dd%d" % (p["dice_count"], int(p["die_size"])) if p["dice_count"] else ""
        n += (num.signed(p["flat"]) if n else str(p["flat"])) if p["flat"] or not n else ""
        said.append("%s %s" % (n, tr("damage_type." + p["damage_type"])) if p["damage_type"] else n)
    text = " + ".join(said)
    if times(group) > 1:
        text = tr("spell_damage.times", n=times(group), text=text)
    if what(group):
        text = "%s %s" % (small(word(tr, group)), text)
    return "%s (%s)" % (text, case_words(tr, group)) if case(group) else text


def full_all(tr, ch, spell):
    return "; ".join(full(tr, g) for g in groups(ch, spell))


def label(tr, group, first=True):
    """The words of a button: "Damage 5d6"; a throw that does not follow the cast says its case too."""
    text = "%s %s" % (word(tr, group), dice(group))
    if times(group) > 1:
        text += tr("spell_damage.each", n=times(group))
    return text if not case(group) or first and at_once(group) else "%s: %s" % (case_words(tr, group), small(text))


def labels(tr, session, spid):
    """((number of the throw, the words of its button, the words for the hover), ...) of a spell of the hero."""
    ch = session.character
    sp = next((x for x in ch.spells if x.spid == spid), None) if ch is not None else None
    if sp is None:
        return ()
    return tuple((i, label(tr, g, not i), full(tr, g)) for i, g in enumerate(groups(ch, sp)))


def capital(text):
    return text[:1].upper() + text[1:]
