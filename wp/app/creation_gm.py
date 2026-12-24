"""A start agreed with the game master (package 87A2 B; RULES/creation.md "From the GM"), Qt-free. A choice of the draft
taken while the switch "free, decided by the GM" is on has the mark "gm": it is applied BEFORE the paid ones of its part (a
gift is the base, what is bought stands on it) and its price is given back inside the same step, never counted anew."""
from dataclasses import replace

from wp.app.purchases import PLENTY
from wp.commands import CommandError
from wp.commands import dispatch as character_dispatch
from wp.core import weapons as wpn

STEPS = ("race", "class", "training", "things")      # the steps of the window that have the switch
LEVEL = "set_mastery"                                # "the level from the GM" of a weapon group
RAISE = "buy_weapon_grade"
NEVER = ("equip_item", "unequip_item", "equip_hands", "unequip_hands", "move_item", "move_hand_item", "set_mastery_pick",
         "set_ability_choice", "set_held_by", "set_weapon_use", "set_weapon_continues", "set_item_org", "set_food",
         "set_money")                                # it gives nothing: never marked


ADD = {"catalog_buy": "catalog_add", "pack_buy": "pack_add"}


def given(ch, command, params):
    """dispatch() for nothing: the purse is full for the command, then it is what it was (and what the choice brings)."""
    rich = replace(ch, training=PLENTY, coins=PLENTY)
    try:
        done = character_dispatch(rich, command, **params)
    except CommandError:               # no price in the catalog: it is added
        if command not in ADD:
            raise
        done = character_dispatch(rich, ADD[command], **params)
    s = done.state
    return replace(done, state=replace(s, training=ch.training + max(0, s.training - PLENTY),
                                       coins=ch.coins + max(0, s.coins - PLENTY)))


def refusal(ch, command, params):
    """Why it cannot be given, or None."""
    try:
        given(ch, command, params)
    except CommandError as e:
        return e
    return None


def steps(session):
    """The accepted gifts, in the order taken."""
    return [s for s in session.draft["steps"] if s.get("gm") and session.result(s["key"]).ok]


def words(tr, session):
    """The gifts in words, the same ones together: ("Weapon mastery: Swords: Skilled", "Dagger x2", ...)."""
    from wp.app import creation_rows as rows
    found = {}
    for s in steps(session):
        text = rows.step_label(tr, session, s)
        found[text] = found.get(text, 0) + 1
    return tuple(text if n == 1 else tr("creation.gm.times", name=text, n=n) for text, n in found.items())


# ------------------------------------------------------------------ the level of a weapon group

def _of_group(session, wid):
    return [s for s in steps(session) if s["cmd"] in (LEVEL, RAISE) and s["params"].get("wid") == wid]


def level(session, wid):
    """The level the GM gave (0 = none)."""
    found = _of_group(session, wid)
    named = [int(s["params"]["grades"]) for s in found if s["cmd"] == LEVEL]
    return min(wpn.MAX_LEVEL, sum(named[-1:]) + sum(1 for s in found if s["cmd"] == RAISE))


def levels(tr):
    """((level, its name), ...) of the list "level from the GM"."""
    return tuple((n, tr("mastery.level.%d" % n)) for n in range(wpn.MAX_LEVEL + 1))


def set_level(session, wid, wanted):
    """The level from the GM instead of the one given before; 0 takes the gift away. What was bought stays on top."""
    from wp.app import creation as cr
    from wp.app import mastery_data as md
    params = md.node_params(session, wid)
    gone = {s["key"] for s in _of_group(session, wid)}
    session.draft["steps"] = [s for s in session.draft["steps"] if s["key"] not in gone]
    if wanted:
        cr.add_step(session.draft, LEVEL, cr.plain(dict(params, grades=int(wanted))), gm=True)
    return session.rebuild()


def own_level(session, wid):
    """(the level of a group without gifts of talents, the part of it that comes from the basics of its parents)."""
    from wp.model import mastery as mst
    n, level = mst.node(session.character, wid), mst.own_level(session.character, wid)
    return level, 0 if n is None else max(0, level - n.weapon.grades)


def noted(ch, kind, name, given):
    """The note of the new character: what the GM gave."""
    return character_dispatch(ch, "add_note", kind=kind, name=name, text="\n".join(given)).state
