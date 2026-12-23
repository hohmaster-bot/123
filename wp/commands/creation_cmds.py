"""The last command of the creation of a character (package 82 E, RULES/creation.md): the training that is left burns,
the journal begins anew with one line "Created: <race>, <class>, level N"."""
from dataclasses import replace

from wp.commands.base import command, commit


@command
def mark_created(ch, race="", cls=""):
    new = replace(ch, training=0, log=(), log_seq=0)
    return commit(new, "mark_created", "created: %s, %s, level %d" % (race, cls, ch.level), {"level": ch.level})
