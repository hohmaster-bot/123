"""Effects on a target the player chooses (package 48, Q354 was a bug: RULES/classes.md "Kompetenciya famil'yara").

A catalog ability may say what the player chooses for it (entry field "choice": "skill"); its effects name the chosen
target with the placeholder "@choice" (e.g. target "skill:@choice"). The feat stores the kind (Feat.choice_kind) and
the player's pick (Feat.choice, a skill name of the character) as base data; the target is put together on read:
- effects(f): the feat's effects with "@choice" replaced by the pick; while nothing is chosen the placeholder effects
  count for nothing (they are left out);
- missing(ch): ((feat id, kind), ...) of the abilities whose choice is still empty (the class view warns
  "choice_needed"; the app warns, never blocks).
The command set_ability_choice(fid, value) stores the pick (wp/commands/class_cmds.py).
Package 49 (owner, Q365 was a bug: the familiar skill "pozvolyaet schitat' ego specializirovannym i prodvinutym"): an
ability may say that the chosen skill COUNTS as a tier (entry field "choice_tier": "specialized"; Feat.choice_tier).
The stored skill tier never changes; skills(ch) gives the skills with the counted tier on read (the roll, the free
ranks up to the level, the prices, the skills view).
"""
from dataclasses import replace

from wp.model import template

PLACEHOLDER = "@choice"
ITEM = "item"                          # any thing of the character (package 87C)
GROUP = "group"                        # a weapon group (queue task 65)
SKILL, STAT, LIST, WEAPON, HELD = "skill", "stat", "list", "weapon", "held"      # list (package 87A2): the words of the entry (Feat.choice_options)
NOT_CHOSEN = "?"
KINDS = (SKILL, STAT, LIST, WEAPON, HELD, GROUP)                  # package 51 (G3): a stat choice too ("+2 to a stat of the player's choice":
                                       # effect target "stat:@choice"), race abilities may ask a choice as well


def effects(f):
    out = []
    for e in f.effects:
        if PLACEHOLDER in e.situational + e.note:      # the chosen word stands in the name of the bonus
            word = f.choice or NOT_CHOSEN
            e = replace(e, situational=e.situational.replace(PLACEHOLDER, word), note=e.note.replace(PLACEHOLDER, word))
        if PLACEHOLDER not in e.target:
            out.append(e)
        elif f.choice:
            out.append(replace(e, target=e.target.replace(PLACEHOLDER, f.choice)))
    return tuple(out)


def _every_skill():
    """The skills of the catalog that need no word of their own (package 102, A5: "a skill chosen by the wizard" = any skill)."""
    from wp.catalog import store
    return tuple(e["id"] for e in store.load_shipped("skills").entries if not e.get("param"))


def options(ch, kind, feat=None):
    """((value, label), ...) the player may pick for a choice kind: his skills and those of the catalog / the six stats."""
    if kind == STAT:
        from wp.model.character import ABILITIES
        return tuple((a, a) for a in ABILITIES)
    if kind == SKILL:
        return tuple((x, x) for x in dict.fromkeys([s.name for s in ch.skills] + list(_every_skill())))
    if kind == LIST and feat is not None:
        own = (feat.choice,) if feat.choice and feat.choice not in feat.choice_options else ()
        return tuple((x, x) for x in tuple(feat.choice_options) + own)
    if kind == WEAPON:                                   # package 87A2: one weapon of his ("the focus")
        from wp.model import mastery as mst
        return tuple((it.iid, it.name) for it in ch.items if it.kind == "weapon" and mst.can_be_named(it))
    if kind == ITEM:
        return tuple((it.iid, it.name) for it in ch.items)
    if kind == GROUP:                                    # the groups he knows and the ones of his weapons
        from wp.model import mastery as mst
        from wp.model import records as rec
        found = [e.gid for e in ch.weapons if not mst.is_named(e.gid)] + [g for it in ch.items for g in rec.attack_groups(it, ch)]
        return tuple(sorted(((g, mst.stored_title(ch, g) or g) for g in dict.fromkeys(found) if not mst.is_named(g)), key=lambda x: x[1].casefold()))
    if kind == HELD:                                     # package 89B: any weapon he owns, for a device that holds it
        from wp.model import records as rec
        return tuple((it.iid, it.name) for it in ch.items if it.groups and not rec.is_shield(it))
    return ()


def said(ch, f):
    """The chosen thing in words, never its id (queue task 65)."""
    return next((label for value, label in options(ch, f.choice_kind, f) if value == f.choice), f.choice)


def view(ch):
    """Package 51 (G3): every ability of the character that asks a choice: (fid, title, kind, choice, options)."""
    return tuple((f.fid, f.title or f.fid, f.choice_kind, f.choice, options(ch, f.choice_kind, f))
                 for f in ch.feats if f.choice_kind)


def own_words(ch):
    """The abilities whose choice may be a word of the player (package 88)."""
    return frozenset(f.fid for f in ch.feats if f.choice_own)


def missing(ch):
    return tuple((f.fid, f.choice_kind) for f in ch.feats if f.choice_kind and not f.choice)


def counted_tiers(ch):
    """{skill name: tier} the chosen skills count as (the highest one when several abilities name a skill)."""
    from wp.core import skills as sk
    out = {}
    for f in ch.feats:
        tier = getattr(f, "choice_tier", "")
        if f.choice_kind == "skill" and f.choice and tier in sk.TIERS:
            if sk.TIERS.index(tier) > sk.TIERS.index(out.get(f.choice, sk.NORMAL)):
                out[f.choice] = tier
    for name, tier in template.skill_tiers(ch):              # package 87C: what a family or an order makes advanced
        if sk.TIERS.index(tier) > sk.TIERS.index(out.get(name, sk.NORMAL)):
            out[name] = tier
    return out


def skills(ch):
    """The skills of the character with the counted tiers (read side; the stored tier is never written)."""
    from wp.core import skills as sk
    tiers = counted_tiers(ch)
    if not tiers:
        return ch.skills
    return tuple(replace(s, tier=tiers[s.name]) if s.name in tiers
                 and sk.TIERS.index(tiers[s.name]) > sk.TIERS.index(s.tier) else s for s in ch.skills)
