"""Race commands (package 36 P3; package 40 P3, owner decisions 3, 4; RULES/races.md "Package 40").

Package 40: the race is a free NAME the player writes; the race abilities come from the catalog one by one
(catalog_buy / catalog_add) or as a ready pack (pack_buy / pack_add: a race pack sets the name). The old take_race /
change_race / buy_race_ability flow is retired (the rule "a race change removes everything with source race:<id>"
too).
set_race_name(name): the race name (journal, undo); "" clears it. The abilities taken stay as they are.
_granted(ch, a, entries, rid): the free feats a race ability grants (package 38: Wall of Bones -> Toughness).
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.model import races


def _granted(ch, a, entries, rid=None, source=""):
    """The free feats an ability grants (package 38): catalog copies, cost 0, held by the ability. Package 39: rid =
    the race of the ability when it is taken from the catalog (else the character's race)."""
    from wp.catalog import feats_catalog as fcat
    try:
        return fcat.granted({f.fid for f in ch.feats}, a.get("grants_feats", ()), entries, a["id"],
                            source or races.source_of(rid or ch.race_id))
    except KeyError as e:
        raise CommandError("the feat %s of %s is not given" % (e.args[0], a["id"]), "grant_entry_needed",
                           values=(e.args[0], a["id"]))


def with_granted(new, granted):
    """The state after an ability was taken (its feat is the last one) with the feats it brings."""
    feat = new.feats[-1]
    feat = replace(feat, brought=feat.brought + tuple("feats:" + g.fid for g in granted))
    return replace(new, feats=new.feats[:-1] + (feat,) + granted)


@command
def set_race_name(ch, name=""):
    from wp.app import limits
    if not isinstance(name, str):
        raise CommandError("a race name is a text", "wrong_type", values=("name",), field="name", expected="string")
    name = name.strip()
    if len(name) > limits.get("name_max"):
        raise CommandError("the race name is longer than %d" % limits.get("name_max"), "name_too_long",
                           values=(limits.get("name_max"),))
    old = races.race_name(ch)
    return commit(replace(ch, race_name=name), "set_race_name", "race name %r -> %r" % (old, name), {"name": name})
