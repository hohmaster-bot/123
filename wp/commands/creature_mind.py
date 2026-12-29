"""Does the morale of the hero act on a creature, does its own pain (package 95.4 [OWNER 27 Dec 21:14]; RULES/summons.md "Morale and pain")."""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.commands.summon_cmds import _find, _put


@command
def set_creature_mind(ch, cid="", morale=None, pain=None):
    """The two ticks of the card; None = this one stays."""
    cr = _find(ch, cid)
    new = replace(cr, morale_on=cr.morale_on if morale is None else bool(morale), pain_on=cr.pain_on if pain is None else bool(pain))
    return commit(_put(ch, new), "set_creature_mind", "%s morale %s pain %s" % (cid, new.morale_on, new.pain_on))


@command
def set_creature_pain(ch, cid="", value=0):
    """Its own pain, a number typed or stepped by the player."""
    cr, n = _find(ch, cid), int(value)
    if n < 0:
        raise CommandError("pain is not below 0", "out_of_range", values=(n, 0, ""))
    return commit(_put(ch, replace(cr, pain=n)), "set_creature_pain", "%s %d" % (cid, n))
