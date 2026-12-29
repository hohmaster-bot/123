"""The choice lists of the form editor that come from the code (forms.json enums "code:<name>"; moved out of forms.py in
package 73). of(session, name) -> the allowed values. Qt-free."""

SPELL_SOURCES = ("training", "professionalism")   # package 51 (owner Q377): the source of a learned spell

PACK_KINDS = ("race_abilities", "class_abilities", "feats", "classes")


def _modules():
    from wp.catalog import catalog_filters as cf
    return ("",) + cf.MODULES              # package 46 P4: the module list ("" = no module)


def _change_targets(session):
    """Package 73 (L2): every counter of the sheet a one-time part may change."""
    from wp.commands import changes
    from wp.model.character import Character
    return changes.targets(session.character or Character())


def _trigger_targets(session):
    """What a trigger action may name: a counter, a status of the sheet, a command of the list."""
    from wp.core import triggers
    sids = tuple(s.sid for s in session.character.statuses) if session.character is not None else ()
    return tuple(dict.fromkeys(("",) + _change_targets(session) + sids + tuple(triggers.RUN_COMMANDS)))


def aftermaths(session):
    """((status id, name), ...): what can start when a status ends: the statuses of the sheet (the player's own too),
    then the catalog with the player's entries (packages 56, 73)."""
    from wp.catalog import store as cs
    here = [(s.sid, s.name) for s in (session.character.statuses if session.character is not None else ())]
    have = {i for i, _n in here}
    return tuple(here + [(e["id"], e["name"]) for e, _l in cs.merged(session.catalog("statuses")) if e["id"] not in have])


def word_level(session, word):
    """The mastery level of a card's qualification word (weapons catalog meta, Q135), or None."""
    from wp.catalog import weapons_catalog as wcat
    level = wcat.qualification_levels(session.catalog("weapons")).get(word)
    return None if level is None else int(level)


def pack_entries(session):
    """What a ready pack may hold (package 77): the abilities of races and classes, the feats, the classes; another entry can be
    typed as <kind>:<id>."""
    from wp.catalog import store as cs
    return tuple("%s:%s" % (k, e["id"]) for k in PACK_KINDS for e, _l in cs.merged(session.catalog(k)))


def weapon_kinds(session):
    """The weapons an own weapon may count as (package 99), by name; "" = itself."""
    from wp.catalog import store as cs
    rows = [(str(e.get("name") or e["id"]).casefold(), e["id"]) for e, _l in cs.merged(session.catalog("weapons"))]
    return ("",) + tuple(i for _n, i in sorted(rows))


def of(session, name):
    from wp.commands import pool_cmds
    from wp.core import derived, effects
    from wp.core import rerolls, resource_types, skills, triggers
    from wp.core import weapons as wpn
    from wp.model.character import ABILITIES
    from wp.model import pool_actions, screen_view, usage
    if name == "weapon_kinds":
        return weapon_kinds(session)
    if name == "spell_whats":               # package 91: what the dice of a spell are, for whom or when
        from wp.model.class_types import WHATS
        return WHATS
    if name == "spell_cases":
        from wp.app import spell_throws
        return spell_throws.CASES
    if name == "one_shot_resources":
        return _change_targets(session)
    if name == "mastery_levels":            # package 79 (Q523): 0 = not needed, then the names of the levels
        return tuple(str(n) for n in range(int(wpn.MAX_LEVEL) + 1))
    if name == "weapon_icons":              # package 79b: "" = the picture of the weapon group
        from wp.app import icons as ic
        return ("",) + ic.names()
    if name == "aftermaths":
        return ("",) + tuple(i for i, _n in aftermaths(session))
    if name == "pack_entries":
        return ("",) + pack_entries(session)
    if name == "trigger_targets":
        return _trigger_targets(session)
    own = tuple("pool:" + p.pid for p in session.character.pools) if name == "pool_action_sides" else ()
    return {"sizes": derived.SIZES, "recharges": usage.SHOWN, "restores": pool_cmds.RESTORES,
            "pool_places": resource_types.WHERE, "pool_action_kinds": resource_types.ACTION_KINDS,
            "pool_action_sides": ("", resource_types.SELF) + tuple(pool_actions.SHEET),
            "durations": effects.PICKED_ENDS + (effects.TICKS,),
            "trigger_events": triggers.EVENTS + (triggers.MANUAL,), "trigger_actions": ("",) + triggers.ACTIONS,
            "reroll_recharges": rerolls.RECHARGES, "skill_tiers": skills.TIERS, "abilities": ABILITIES,
            "modules": _modules(), "attack_sources": ("",) + ABILITIES + tuple(screen_view.RECORD + r.rid for r in session.character.attacks), "spell_sources": SPELL_SOURCES}[name] + own
